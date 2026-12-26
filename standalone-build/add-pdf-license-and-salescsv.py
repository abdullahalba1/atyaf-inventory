#!/usr/bin/env python3
"""Add PDF drag-drop for licenses + CSV import button for sales."""
import re
from pathlib import Path

TARGETS = [
    Path('/home/user/atyaf-inventory/index.html'),
    Path('/home/user/atyaf-inventory/standalone-build/index.html'),
    Path('/home/user/atyaf-inventory/standalone-build/pwa/index.html'),
]

# --- 1) LICENSES: swap doc-label & add drop zone in licenses() view ---
OLD_LIC_VIEW = " licenses(){return head('التراخيص',addBtn('licenses'))+list('licenses',[['الاسم',T('name')],['النوع',T('type')],['الرقم',T('number')],['الجهة',T('issuer')],['الإصدار',T('start')],['الانتهاء',T('end')],['المنبه',signal],['الوثيقة',r=>r.img?`<button data-a=\"doc\" data-id=\"${r.id}\">عرض</button>`:'—']])},"
NEW_LIC_VIEW = r""" licenses(){return head('التراخيص',`<button class="p" data-a="licdrop">${I('up')}سحب/رفع ملف PDF</button>`+addBtn('licenses'))+`<div class="licdrop" id="licdrop"><b>اسحب ملف PDF هنا</b><small>سيُضاف تلقائياً للترخيص الذي يطابق اسمه، أو يفتح نموذج ترخيص جديد باسم الملف</small></div><input type="file" id="licfile" accept=".pdf,application/pdf,image/*" hidden><input type="file" id="licfilefor" accept=".pdf,application/pdf,image/*" hidden>`+list('licenses',[['الاسم',T('name')],['النوع',T('type')],['الرقم',T('number')],['الجهة',T('issuer')],['الإصدار',T('start')],['الانتهاء',T('end')],['المنبه',signal],['الوثيقة',r=>r.img?`<button data-a="doc" data-id="${r.id}">عرض</button><button data-a="changedoc" data-id="${r.id}">تغيير</button>`:`<button data-a="changedoc" data-id="${r.id}">إرفاق</button>`]])},"""

# --- 2) licBtns in dashboard: add "تغيير الملف" ---
OLD_LICBTNS = "const licBtns=r=>`${r.img?`<button data-a=\"doc\" data-id=\"${r.id}\">الوثيقة</button>`:''}<button data-a=\"edit\" data-c=\"licenses\" data-id=\"${r.id}\">${I('edit')}تعديل وتحديث</button>`;"
NEW_LICBTNS = "const licBtns=r=>`${r.img?`<button data-a=\"doc\" data-id=\"${r.id}\">الوثيقة</button>`:''}<button data-a=\"changedoc\" data-id=\"${r.id}\">${r.img?'تغيير':'إرفاق'} ملف</button><button data-a=\"edit\" data-c=\"licenses\" data-id=\"${r.id}\">${I('edit')}تعديل</button>`;"

# --- 3) doc(d) action: PDF-aware viewer ---
OLD_DOC = " doc(d){const l=D.licenses[d.id];if(l?.img)modal(`<h2 style=\"margin-top:0\">${esc(l.name)}</h2><img src=\"${esc(l.img)}\" alt=\"${esc(l.name)}\" style=\"display:block;margin:0 auto 14px;border-radius:14px\"><button class=\"p\" data-a=\"close\">إغلاق</button>`)},"
NEW_DOC = " doc(d){const l=D.licenses[d.id];if(!l?.img)return;const isPdf=/^data:application\\/pdf/.test(l.img);const body=isPdf?`<iframe src=\"${esc(l.img)}\" style=\"display:block;margin:0 auto 14px;width:100%;height:70vh;border:1px solid #333;border-radius:14px;background:#fff\" title=\"${esc(l.name)}\"></iframe>`:`<img src=\"${esc(l.img)}\" alt=\"${esc(l.name)}\" style=\"display:block;margin:0 auto 14px;border-radius:14px;max-width:100%;max-height:70vh\">`;modal(`<h2 style=\"margin-top:0\">${esc(l.name)}</h2>${body}<div class=\"row wrap\"><button data-a=\"changedoc\" data-id=\"${l.id}\">تغيير الملف</button><a class=\"btn\" href=\"${esc(l.img)}\" download=\"${esc(l.name)}${isPdf?'.pdf':''}\">تنزيل</a><button class=\"p\" data-a=\"close\">إغلاق</button></div>`)},"

# --- 4) Add actions: licdrop, changedoc, importsales ---
#     Insert them right after `import(){$('#csvfile').click()},`
OLD_IMPORT_ACT = " import(){$('#csvfile').click()},"
NEW_IMPORT_ACT = r""" import(){$('#csvfile').click()},
 licdrop(){$('#licfile').click()},
 changedoc(d){const i=$('#licfilefor');i.dataset.lic=d.id;i.click()},
 importsales(){$('#salescsvfile').click()},"""

# --- 5) Change-event handler: read files for license + sales import ---
OLD_CHANGE = "document.addEventListener('change',e=>{const t=e.target;\n  if(t.id==='csvfile'&&t.files[0]){importCSV(t.files[0]).catch(()=>toast('تعذّرت قراءة الملف'));t.value=''}"
NEW_CHANGE = """document.addEventListener('change',e=>{const t=e.target;
  if(t.id==='csvfile'&&t.files[0]){importCSV(t.files[0]).catch(()=>toast('تعذّرت قراءة الملف'));t.value=''}
  if(t.id==='licfile'&&t.files[0]){handleLicenseFile(t.files[0]).catch(err=>toast('تعذّرت قراءة الملف'));t.value=''}
  if(t.id==='licfilefor'&&t.files[0]){const id=t.dataset.lic;handleLicenseFileFor(id,t.files[0]).catch(err=>toast('تعذّرت قراءة الملف'));t.value=''}
  if(t.id==='salescsvfile'&&t.files[0]){importSalesCSV(t.files[0]).catch(err=>toast('تعذّرت قراءة الملف'));t.value=''}"""

# --- 6) Add helper functions + salesLog button + CSS + drop-zone drag handlers ---
# Insert helpers right before `boot();` at end
HELPERS = r"""
/* ===== Licenses: PDF/image upload ===== */
const normArabic=s=>String(s||'').trim().toLowerCase()
  .replace(/[\u064B-\u0652\u0670\u0640]/g,'')
  .replace(/[إأآا]/g,'ا').replace(/[ىي]/g,'ي').replace(/ة/g,'ه').replace(/ؤ/g,'و').replace(/ئ/g,'ي')
  .replace(/[._\-\s]+/g,' ').replace(/\.(pdf|jpg|jpeg|png|webp)$/i,'').trim();
function readAsDataURL(file){return new Promise((ok,err)=>{const r=new FileReader();r.onload=()=>ok(r.result);r.onerror=()=>err(r.error);r.readAsDataURL(file)})}
async function handleLicenseFile(file){
  const data=await readAsDataURL(file);
  const baseName=file.name.replace(/\.(pdf|jpg|jpeg|png|webp)$/i,'');
  const needle=normArabic(baseName);
  const match=all('licenses').find(l=>normArabic(l.name)===needle);
  if(match){await put('licenses',{...match,img:data});log('التراخيص',`تحديث ملف ترخيص: ${match.name}`);toast(`حُدِّث ملف الترخيص: ${match.name}`);paint()}
  else{edit('licenses');setTimeout(()=>{const f=$('#f');if(!f)return;const n=f.querySelector('[name="name"]');if(n){n.value=baseName}f.dataset.pendingImg=data;toast('ترخيص جديد: أكمل الحقول ثم احفظ')},50)}
}
async function handleLicenseFileFor(id,file){
  const l=D.licenses[id];if(!l)return;
  const data=await readAsDataURL(file);
  await put('licenses',{...l,img:data});
  log('التراخيص',`تغيير ملف ترخيص: ${l.name}`);toast('تم تحديث الملف');paint();
}
/* when creating a license via drag, attach the pendingImg on save */
document.addEventListener('submit',e=>{const f=e.target;if(f.id!=='f'||!f.dataset.pendingImg)return;const img=f.dataset.pendingImg;setTimeout(()=>{const last=all('licenses').slice(-1)[0];if(last&&!last.img){put('licenses',{...last,img})}},150)},true);
/* drag-drop on the licenses drop zone */
document.addEventListener('dragover',e=>{const z=e.target.closest('#licdrop');if(z){e.preventDefault();z.classList.add('over')}});
document.addEventListener('dragleave',e=>{const z=e.target.closest('#licdrop');if(z)z.classList.remove('over')});
document.addEventListener('drop',e=>{const z=e.target.closest('#licdrop');if(!z)return;e.preventDefault();z.classList.remove('over');const f=e.dataTransfer?.files?.[0];if(f)handleLicenseFile(f).catch(()=>toast('تعذّرت قراءة الملف'))});

/* ===== Sales: CSV import ===== */
async function importSalesCSV(file){
  let text;const buf=await file.arrayBuffer();
  try{text=new TextDecoder('utf-8',{fatal:true}).decode(buf)}catch(e){text=new TextDecoder('windows-1256').decode(buf)}
  const [h,...rows]=parseCSV(text);if(!h)return toast('الملف فارغ');
  const idx=(names)=>{for(const n of names){const i=h.findIndex(x=>x.trim()===n);if(i>=0)return i}return -1};
  const iNo=idx(['رقم','رقم الفاتورة','inv','no']),iDate=idx(['التاريخ','date']),iBooks=idx(['الكتب','books','البند']),iSource=idx(['الجهة المقدمة','الجهة','source']),iShare=idx(['النسبة','share']),iCust=idx(['العميل','customer']),iChan=idx(['القناة','channel']),iPay=idx(['طريقة الدفع','الدفع','method']),iTot=idx(['الإجمالي','total']),iPaid=idx(['المدفوع','paid']),iStat=idx(['الحالة','status']);
  if(iTot<0&&iBooks<0)return toast('لا توجد أعمدة متوقعة (الكتب، الإجمالي)');
  let added=0,skipped=0;const plan=[];
  rows.forEach(r=>{
    const total=num(r[iTot]||0);
    const booksCell=(r[iBooks]||'').trim();
    const lines=booksCell?booksCell.split(/[،,]+/).map(x=>x.trim()).filter(Boolean).map(seg=>{
      const m=seg.match(/^(.+?)\s*[×x]\s*(\d+)\s*$/);
      const title=m?m[1].trim():seg,qty=m?+m[2]:1;
      const item=all('items').find(i=>i.title===title);
      return{title,qty,price:item?num(item.price):0,source:item?.source||(iSource>=0?r[iSource]:'')};
    }):[];
    if(!lines.length&&total<=0)return skipped++;
    const inv=(iNo>=0?r[iNo]:'').trim()||nextInv();
    const existing=all('sales').find(s=>String(s.inv||s.no)===inv);
    if(existing)return skipped++;
    const paid=iPaid>=0?num(r[iPaid]):total;
    const status=(iStat>=0?r[iStat]:'').trim();
    const ts=iDate>=0&&r[iDate]?new Date(r[iDate]).getTime()||Date.now():Date.now();
    plan.push({inv,no:nextNo()+plan.length,customer:(iCust>=0?r[iCust]:'').trim(),channel:(iChan>=0?r[iChan]:'').trim()||'استيراد CSV',method:(iPay>=0?r[iPay]:'').trim()||'تحويل',share:iShare>=0?r[iShare]:'',total,paid,sub:total,disc:0,tax:0,fee:0,lines,ts,returned:/مرتجع/.test(status)||undefined,imported:true});
  });
  if(!plan.length)return toast(skipped?`تم تجاهل ${skipped} صف (مكرر أو بلا بيانات)`:'لا توجد صفوف صالحة');
  ask(`سيُستورد ${plan.length} فاتورة${skipped?`، ويُتجاهل ${skipped} مكرر/بلا بيانات`:''}. متابعة؟`,async()=>{
    for(const s of plan){s.id=uid();await put('sales',s);added++}
    log('المبيعات',`استيراد CSV: ${added} فاتورة`);toast(`استُوردت ${added} فاتورة`);paint();
  });
}
"""

# salesLog tab 0: add import button next to تصدير CSV
OLD_SALES_HEAD = "body=head('الفواتير','<button data-a=\"salescsv\">تصدير CSV</button>')+table(c,all('sales'),'لا توجد فواتير بعد')"
NEW_SALES_HEAD = "body=head('الفواتير','<button data-a=\"importsales\">'+I('up')+'استيراد CSV</button><button data-a=\"salescsv\">'+I('down')+'تصدير CSV</button>')+'<input type=\"file\" id=\"salescsvfile\" accept=\".csv,text/csv\" hidden>'+table(c,all('sales'),'لا توجد فواتير بعد')"

# Minimal CSS for drop zone — append into a style block.
CSS_SNIPPET = ".licdrop{border:2px dashed #666;border-radius:14px;padding:22px;text-align:center;margin:0 0 16px;background:rgba(255,255,255,.03);cursor:pointer;transition:all .2s}.licdrop b{display:block;font-size:16px;margin-bottom:6px}.licdrop small{color:#aaa}.licdrop.over{border-color:#8b1e2d;background:rgba(139,30,45,.12)}"

def patch(p):
    s = p.read_text(encoding='utf-8')
    changes = 0
    for old,new in [(OLD_LIC_VIEW,NEW_LIC_VIEW),(OLD_LICBTNS,NEW_LICBTNS),(OLD_DOC,NEW_DOC),
                    (OLD_IMPORT_ACT,NEW_IMPORT_ACT),(OLD_CHANGE,NEW_CHANGE),(OLD_SALES_HEAD,NEW_SALES_HEAD)]:
        if old in s:
            s = s.replace(old, new, 1); changes += 1
        else:
            print(f"  MISS in {p.name}: {old[:60]}...")
    # Inject helpers right before boot();
    if 'async function handleLicenseFile' not in s:
        s = s.replace('\nboot();', HELPERS + '\nboot();', 1); changes += 1
    # Inject CSS once right before </style>
    if '.licdrop{' not in s:
        s = s.replace('</style>', CSS_SNIPPET + '</style>', 1); changes += 1
    p.write_text(s, encoding='utf-8')
    print(f"OK {p} ({changes} patches)")

for p in TARGETS: patch(p)
