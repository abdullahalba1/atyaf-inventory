#!/usr/bin/env python3
"""Improve license auto-fill: normalize Arabic digits, add OCR fallback, auto-update on change."""
import re
from pathlib import Path

TARGETS = [
    Path('/home/user/atyaf-inventory/index.html'),
    Path('/home/user/atyaf-inventory/standalone-build/index.html'),
    Path('/home/user/atyaf-inventory/standalone-build/pwa/index.html'),
]

# Replace the whole block from `/* --- PDF.js lazy loader ---` through
# the end of `sniffLicense` function with an improved version.
OLD_BLOCK_START = "/* --- PDF.js lazy loader (uses CDN; falls back silently offline) --- */"
OLD_BLOCK_END = "async function handleLicenseFile(file){"

NEW_BLOCK = r"""/* --- Lazy loaders (PDF.js + Tesseract OCR) --- */
let pdfjsLib=null,pdfjsPending=null,tessPending=null;
function loadScript(src){return new Promise(ok=>{const s=document.createElement('script');s.src=src;s.onload=()=>ok(true);s.onerror=()=>ok(false);document.head.appendChild(s)})}
async function loadPdfJs(){
  if(pdfjsLib)return pdfjsLib;if(pdfjsPending)return pdfjsPending;
  pdfjsPending=(async()=>{
    const cdns=['https://cdnjs.cloudflare.com/ajax/libs/pdf.js/4.0.379/pdf.min.js','https://cdn.jsdelivr.net/npm/pdfjs-dist@4.0.379/build/pdf.min.js'];
    for(const u of cdns){if(await loadScript(u)){if(window.pdfjsLib){try{window.pdfjsLib.GlobalWorkerOptions.workerSrc=u.replace('pdf.min.js','pdf.worker.min.js');pdfjsLib=window.pdfjsLib;return pdfjsLib}catch(e){}}}}
    return null;
  })();
  return pdfjsPending;
}
async function loadTesseract(){
  if(window.Tesseract)return window.Tesseract;
  if(tessPending)return tessPending;
  tessPending=(async()=>{const ok=await loadScript('https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js')||await loadScript('https://unpkg.com/tesseract.js@5/dist/tesseract.min.js');return ok?window.Tesseract:null})();
  return tessPending;
}
async function extractPdfText(file){
  const lib=await loadPdfJs();if(!lib)return {text:'',lib:null};
  const buf=await file.arrayBuffer();
  try{
    const pdf=await lib.getDocument({data:buf}).promise;
    let out='';
    for(let p=1;p<=Math.min(pdf.numPages,5);p++){
      const page=await pdf.getPage(p);
      const tc=await page.getTextContent();
      out+=tc.items.map(i=>i.str).join(' ')+'\n';
    }
    return {text:out,lib,pdf};
  }catch(e){return {text:'',lib:null}}
}
async function ocrPdfOrImage(file,onProgress){
  const Tess=await loadTesseract();if(!Tess){toast('تعذّر تحميل التعرف الضوئي');return ''}
  try{
    let imageSrc=file;
    if(/\.pdf$/i.test(file.name)){
      const {lib}=await extractPdfText(file);if(!lib)return '';
      const buf=await file.arrayBuffer();
      const pdf=await lib.getDocument({data:buf}).promise;
      const page=await pdf.getPage(1);
      const viewport=page.getViewport({scale:2});
      const canvas=document.createElement('canvas');canvas.width=viewport.width;canvas.height=viewport.height;
      await page.render({canvasContext:canvas.getContext('2d'),viewport}).promise;
      imageSrc=canvas.toDataURL('image/png');
    }
    const res=await Tess.recognize(imageSrc,'ara+eng',{logger:m=>onProgress?.(m)});
    return res?.data?.text||'';
  }catch(e){console.warn('OCR failed',e);return ''}
}
/* --- Normalize Arabic-Indic digits + Arabic letter variants --- */
const AR_DIGITS={'٠':'0','١':'1','٢':'2','٣':'3','٤':'4','٥':'5','٦':'6','٧':'7','٨':'8','٩':'9','۰':'0','۱':'1','۲':'2','۳':'3','۴':'4','۵':'5','۶':'6','۷':'7','۸':'8','۹':'9'};
function normDigits(s){return String(s||'').replace(/[٠-٩۰-۹]/g,c=>AR_DIGITS[c]||c)}
/* --- Heuristics for Saudi license documents --- */
function sniffLicense(rawText,fallbackName){
  const t=normDigits(rawText||'').replace(/\u200f|\u200e/g,' ');
  const found={};
  // TYPE
  const types=[
    [/سجل\s*تجاري|commercial\s*register/i,'سجل تجاري'],
    [/رخصة\s*بلدية|municipal\s*license/i,'رخصة بلدية'],
    [/دفاع\s*مدني|civil\s*defense/i,'دفاع مدني'],
    [/ترخيص\s*(?:نشر|دار\s*نشر)|publishing\s*license|وزارة\s*الإعلام|هيئة\s*(?:الأدب|الإعلام)/i,'ترخيص نشر'],
    [/فسح\s*كتاب|فسح|book\s*clearance/i,'فسح كتاب'],
    [/ردمك|isbn/i,'ردمك (ISBN)'],
    [/رقم\s*إيداع|deposit\s*number/i,'رقم إيداع'],
  ];
  for(const[re,v]of types){if(re.test(t)){found.type=v;break}}
  // ISSUER
  const issuers=[
    [/وزارة\s*التجارة/,'وزارة التجارة'],
    [/وزارة\s*الإعلام/,'وزارة الإعلام'],
    [/هيئة\s*الإعلام(?:\s*المرئي\s*والمسموع)?/,'هيئة الإعلام المرئي والمسموع'],
    [/هيئة\s*الأدب(?:\s*والنشر(?:\s*والترجمة)?)?/,'هيئة الأدب والنشر والترجمة'],
    [/أمانة\s*(?:منطقة\s*)?(\S+)/,m=>'أمانة منطقة '+m[1]],
    [/بلدية\s*(\S+)/,m=>'بلدية '+m[1]],
    [/مكتبة\s*الملك\s*فهد(?:\s*الوطنية)?/,'مكتبة الملك فهد الوطنية'],
    [/الدفاع\s*المدني/,'الدفاع المدني'],
  ];
  for(const[re,v]of issuers){const m=t.match(re);if(m){found.issuer=typeof v==='function'?v(m):v;break}}
  // NUMBER — any 7-15 digit run, prefer longer; ignore pure years (19xx/20xx 4-digit)
  const numMatches=[...t.matchAll(/\b(\d{7,15})\b/g)].map(m=>m[1]);
  if(numMatches.length)found.number=numMatches.sort((a,b)=>b.length-a.length)[0];
  // DATES — try Gregorian YYYY-MM-DD or YYYY/MM/DD or DD-MM-YYYY
  const g1=[...t.matchAll(/\b(19|20)(\d{2})[\/\-\.](0?[1-9]|1[0-2])[\/\-\.](0?[1-9]|[12]\d|3[01])\b/g)].map(m=>`${m[1]}${m[2]}-${m[3].padStart(2,'0')}-${m[4].padStart(2,'0')}`);
  const g2=[...t.matchAll(/\b(0?[1-9]|[12]\d|3[01])[\/\-\.](0?[1-9]|1[0-2])[\/\-\.](19|20)(\d{2})\b/g)].map(m=>`${m[3]}${m[4]}-${m[2].padStart(2,'0')}-${m[1].padStart(2,'0')}`);
  const dates=[...new Set([...g1,...g2])].sort();
  if(dates.length){found.start=dates[0];if(dates.length>1)found.end=dates[dates.length-1]}
  // NAME — "الاسم التجاري" / "اسم المنشأة" → value
  const n=t.match(/(?:الاسم\s*التجاري|اسم\s*المنشأة|اسم\s*المحل|Trade\s*Name|Entity\s*Name)\s*[:\-ـ]*\s*([^\n\r]{3,80})/i);
  if(n)found.name=n[1].trim().replace(/\s+/g,' ').replace(/[:\-]+$/,'');
  if(!found.name)found.name=fallbackName||'';
  return found;
}
function fillForm(found){
  const f=$('#f');if(!f)return 0;
  let n=0;
  const set=(k,v)=>{if(!v)return;const el=f.querySelector(`[name="${k}"]`);if(!el)return;el.value=v;el.dispatchEvent(new Event('input',{bubbles:true}));n++};
  set('name',found.name);set('type',found.type);set('number',found.number);set('issuer',found.issuer);set('start',found.start);set('end',found.end);
  return n;
}
async function sniffAll(file,fallbackName){
  toast('جارٍ قراءة الملف…');
  const {text}=await extractPdfText(file).catch(()=>({text:''}));
  let found=sniffLicense(text,fallbackName);
  const detected=['type','number','issuer','start','end'].filter(k=>found[k]).length;
  if(detected<2){
    toast('الملف قد يكون مصوّراً — يبدأ التعرف الضوئي (قد يستغرق دقيقة)…');
    const ocr=await ocrPdfOrImage(file,m=>{if(m.status==='recognizing text')toast(`تعرف ضوئي: ${Math.round(m.progress*100)}%`)}).catch(()=>'');
    if(ocr){const found2=sniffLicense(ocr,fallbackName);for(const k of Object.keys(found2))if(found2[k]&&!found[k])found[k]=found2[k]}
  }
  return found;
}
async function handleLicenseFile(file){"""

# Also replace the NO_MATCH branch body to use new sniffAll
OLD_NO_MATCH_BODY = r"""  else{
    toast('جارٍ قراءة الملف…');
    let text='';try{if(/\.pdf$/i.test(file.name))text=await extractPdfText(file)}catch(e){}
    const sniff=sniffLicense(text,baseName);
    edit('licenses');
    setTimeout(()=>{const f=$('#f');if(!f)return;
      const set=(k,v)=>{const el=f.querySelector(`[name="${k}"]`);if(el&&v){el.value=v;el.dispatchEvent(new Event('input',{bubbles:true}))}};
      set('name',sniff.name);set('type',sniff.type);set('number',sniff.number);set('issuer',sniff.issuer);set('start',sniff.start);set('end',sniff.end);
      f.dataset.pendingImg=data;
      toast(sniff.type||sniff.number?'عُبِّئت الحقول — راجع واحفظ':'ترخيص جديد: أكمل الحقول ثم احفظ');
    },80);
  }"""
NEW_NO_MATCH_BODY = r"""  else{
    const found=await sniffAll(file,baseName);
    edit('licenses');
    await new Promise(r=>setTimeout(r,80));
    const n=fillForm(found);
    const f=$('#f');if(f)f.dataset.pendingImg=data;
    toast(n>1?`عُبِّئت ${n} حقول — راجع واحفظ`:'لم أتمكن من استخراج كل البيانات — أكمل يدوياً');
  }"""

# Replace handleLicenseFileFor to re-sniff & update fields on file change
OLD_HLFF = r"""async function handleLicenseFileFor(id,file){
  const l=D.licenses[id];if(!l)return;
  const data=await readAsDataURL(file);
  await put('licenses',{...l,img:data});
  log('التراخيص',`تغيير ملف ترخيص: ${l.name}`);toast('تم تحديث الملف');paint();
}"""
NEW_HLFF = r"""async function handleLicenseFileFor(id,file){
  const l=D.licenses[id];if(!l)return;
  const data=await readAsDataURL(file);
  const found=await sniffAll(file,l.name).catch(()=>({}));
  const updates={img:data};
  const changed=[];
  for(const k of ['type','number','issuer','start','end']){
    if(found[k]&&found[k]!==l[k]){updates[k]=found[k];changed.push(k)}
  }
  if(changed.length){
    const map={type:'النوع',number:'الرقم',issuer:'الجهة',start:'تاريخ الإصدار',end:'تاريخ الانتهاء'};
    ask(`الملف يحتوي بيانات جديدة: ${changed.map(k=>map[k]).join('، ')}. تحديث بيانات الترخيص؟`,async()=>{
      await put('licenses',{...l,...updates});log('التراخيص',`تحديث ملف + بيانات ترخيص: ${l.name}`);toast('تم تحديث الملف والبيانات');paint();
    });
    // Also store the new file immediately so the user keeps the upload even if they decline the field update
    setTimeout(async()=>{if(D.licenses[id]?.img===l.img){await put('licenses',{...l,img:data});paint()}},100);
  }else{
    await put('licenses',{...l,img:data});
    log('التراخيص',`تغيير ملف ترخيص: ${l.name}`);toast('تم تحديث الملف');paint();
  }
}"""

def patch(p):
    s = p.read_text(encoding='utf-8')
    changes = 0
    # Replace block from loader through sniffLicense end (up to handleLicenseFile signature)
    i0 = s.find(OLD_BLOCK_START)
    i1 = s.find(OLD_BLOCK_END, i0)
    if i0 < 0 or i1 < 0:
        print(f"  MISS block in {p.name}")
    else:
        s = s[:i0] + NEW_BLOCK + s[i1 + len(OLD_BLOCK_END):]; changes += 1
    # Replace the no-match branch
    if OLD_NO_MATCH_BODY in s:
        s = s.replace(OLD_NO_MATCH_BODY, NEW_NO_MATCH_BODY, 1); changes += 1
    else:
        print(f"  MISS NO_MATCH in {p.name}")
    # Replace changedoc handler
    if OLD_HLFF in s:
        s = s.replace(OLD_HLFF, NEW_HLFF, 1); changes += 1
    else:
        print(f"  MISS HLFF in {p.name}")
    p.write_text(s, encoding='utf-8')
    print(f"OK {p} ({changes} patches)")

for p in TARGETS: patch(p)
