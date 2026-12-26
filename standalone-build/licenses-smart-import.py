#!/usr/bin/env python3
"""Switch licenses to click-to-choose + auto-fill fields from PDF content."""
import re
from pathlib import Path

TARGETS = [
    Path('/home/user/atyaf-inventory/index.html'),
    Path('/home/user/atyaf-inventory/standalone-build/index.html'),
    Path('/home/user/atyaf-inventory/standalone-build/pwa/index.html'),
]

OLD_HEADER_BTN = "`<button class=\"p\" data-a=\"licdrop\">${I('up')}سحب/رفع ملف PDF</button>`+addBtn('licenses')"
NEW_HEADER_BTN = "`<button class=\"p\" data-a=\"licdrop\">${I('up')}اختيار ملف PDF</button>`+addBtn('licenses')"

OLD_DROP_ZONE = '<div class="licdrop" id="licdrop"><b>اسحب ملف PDF هنا</b><small>سيُضاف تلقائياً للترخيص الذي يطابق اسمه، أو يفتح نموذج ترخيص جديد باسم الملف</small></div>'
NEW_DROP_ZONE = '<div class="licdrop" id="licdrop" data-a="licdrop" role="button" tabindex="0"><b>اختر ملف ترخيص (PDF أو صورة)</b><small>سيُقرأ الملف ويعبّئ الحقول تلقائياً. إن تطابق الاسم مع ترخيص موجود، يُحدَّث ملفه مباشرة</small></div>'

# Replace handleLicenseFile with a smart version that extracts text and auto-fills
OLD_HLF_SIG = "async function handleLicenseFile(file){"
NEW_HLF = r"""/* --- PDF.js lazy loader (uses CDN; falls back silently offline) --- */
let pdfjsLib=null,pdfjsPending=null;
async function loadPdfJs(){
  if(pdfjsLib)return pdfjsLib;
  if(pdfjsPending)return pdfjsPending;
  pdfjsPending=new Promise((ok)=>{
    const s=document.createElement('script');
    s.src='https://cdnjs.cloudflare.com/ajax/libs/pdf.js/4.0.379/pdf.min.js';
    s.onload=()=>{try{window.pdfjsLib.GlobalWorkerOptions.workerSrc='https://cdnjs.cloudflare.com/ajax/libs/pdf.js/4.0.379/pdf.worker.min.js';pdfjsLib=window.pdfjsLib;ok(pdfjsLib)}catch(e){ok(null)}};
    s.onerror=()=>ok(null);
    document.head.appendChild(s);
  });
  return pdfjsPending;
}
async function extractPdfText(file){
  const lib=await loadPdfJs();if(!lib)return '';
  const buf=await file.arrayBuffer();
  try{
    const pdf=await lib.getDocument({data:buf}).promise;
    let out='';
    for(let p=1;p<=Math.min(pdf.numPages,5);p++){
      const page=await pdf.getPage(p);
      const tc=await page.getTextContent();
      out+=tc.items.map(i=>i.str).join(' ')+'\n';
    }
    return out;
  }catch(e){return ''}
}
/* --- Heuristics for Saudi license documents --- */
function sniffLicense(text,fallbackName){
  const t=text||'';
  const types=[
    [/سجل\s*تجاري|commercial\s*register/i,'سجل تجاري'],
    [/رخصة\s*بلدية|municipal\s*license/i,'رخصة بلدية'],
    [/دفاع\s*مدني|civil\s*defense/i,'دفاع مدني'],
    [/ترخيص\s*نشر|publishing\s*license|وزارة\s*الإعلام|هيئة\s*الإعلام/i,'ترخيص نشر'],
    [/فسح\s*كتاب|فسح|book\s*clearance/i,'فسح كتاب'],
    [/ردمك|isbn/i,'ردمك (ISBN)'],
    [/رقم\s*إيداع|deposit\s*number/i,'رقم إيداع'],
  ];
  let type='';for(const[re,v]of types){if(re.test(t)){type=v;break}}
  const issuers=[
    [/وزارة\s*التجارة/,'وزارة التجارة'],
    [/وزارة\s*الإعلام/,'وزارة الإعلام'],
    [/هيئة\s*الإعلام/,'هيئة الإعلام المرئي والمسموع'],
    [/هيئة\s*الأدب/,'هيئة الأدب والنشر والترجمة'],
    [/أمانة\s*منطقة\s*\S+/,(m)=>m[0]],
    [/بلدية\s*\S+/,(m)=>m[0]],
    [/مكتبة\s*الملك\s*فهد/,'مكتبة الملك فهد الوطنية'],
    [/الدفاع\s*المدني/,'الدفاع المدني'],
  ];
  let issuer='';for(const[re,v]of issuers){const m=t.match(re);if(m){issuer=typeof v==='function'?v(m):v;break}}
  // Number: 10-digit CR first; otherwise any 7+ digit run
  let number='';
  const cr=t.match(/\b(10\d{8}|20\d{8}|30\d{8}|40\d{8}|70\d{8})\b/);
  if(cr)number=cr[1];
  else{const m=t.match(/(?:رقم|No\.?)[\s:]*([0-9\-\/]{6,20})/i);if(m)number=m[1].trim()}
  if(!number){const any=t.match(/\b\d{7,12}\b/);if(any)number=any[0]}
  // Dates — prefer Gregorian YYYY/MM/DD or YYYY-MM-DD; keep end > start
  const dates=[...t.matchAll(/\b(20\d{2}|19\d{2})[\/\-](0?[1-9]|1[0-2])[\/\-](0?[1-9]|[12]\d|3[01])\b/g)].map(m=>`${m[1]}-${m[2].padStart(2,'0')}-${m[3].padStart(2,'0')}`);
  let start='',end='';
  if(dates.length){const uniq=[...new Set(dates)].sort();start=uniq[0];if(uniq.length>1)end=uniq[uniq.length-1]}
  // Name: try to pull a line that starts with "الاسم التجاري" or similar; else fall back
  let name='';
  const n=t.match(/(?:الاسم\s*التجاري|اسم\s*المنشأة|اسم\s*المحل|Trade\s*Name)\s*[:\-]?\s*([^\n]{3,80})/i);
  if(n)name=n[1].trim().replace(/\s+/g,' ');
  if(!name)name=fallbackName||'';
  return{name,type,number,issuer,start,end};
}
async function handleLicenseFile(file){"""

# The rest of the original handleLicenseFile matches an existing license by
# filename (good). We only extend the "no-match" branch: open the form, run
# sniff on the file and prefill fields.
OLD_NO_MATCH = "  else{edit('licenses');setTimeout(()=>{const f=$('#f');if(!f)return;const n=f.querySelector('[name=\"name\"]');if(n){n.value=baseName}f.dataset.pendingImg=data;toast('ترخيص جديد: أكمل الحقول ثم احفظ')},50)}"
NEW_NO_MATCH = r"""  else{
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

def patch(p):
    s = p.read_text(encoding='utf-8')
    changes = 0
    for old,new in [(OLD_HEADER_BTN,NEW_HEADER_BTN),(OLD_DROP_ZONE,NEW_DROP_ZONE),(OLD_NO_MATCH,NEW_NO_MATCH)]:
        if old in s:
            s = s.replace(old,new,1); changes += 1
        else:
            print(f"  MISS in {p.name}: {old[:60]}...")
    # Inject pdfjs loader + sniff just before `async function handleLicenseFile(file){`
    if 'loadPdfJs' not in s:
        s = s.replace(OLD_HLF_SIG, NEW_HLF, 1); changes += 1
    p.write_text(s, encoding='utf-8')
    print(f"OK {p} ({changes} patches)")

for p in TARGETS: patch(p)
