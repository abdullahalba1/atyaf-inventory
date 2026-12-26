#!/usr/bin/env python3
"""Patch index.html into a standalone (no-Claude) version with embedded data."""
from pathlib import Path
import json, re

SRC = Path('/home/user/atyaf-inventory/index.html')
OUT = Path('/home/user/atyaf-inventory/standalone-build/index.html')
DATA = Path('/home/user/atyaf-inventory/standalone-build/initial-data.json')

html = SRC.read_text(encoding='utf-8')
data = json.loads(DATA.read_text(encoding='utf-8'))

# Transform list-collections into id-keyed objects; items already use .id so
# the existing D[c] = {id: obj} structure needs an object, not an array.
D_init = {}
for coll, rows in data.items():
    if coll == 'config':
        D_init[coll] = rows  # already dict
    elif isinstance(rows, list):
        obj = {}
        for r in rows:
            rid = r.get('id')
            if rid:
                obj[rid] = r
        D_init[coll] = obj
    else:
        D_init[coll] = rows

# 1. Replace the boot() function body to drop Claude and always use localStorage
#    with initial-data as seed.
old_boot = """async function boot(){
  paint();
  try{ai=window.claude?await window.claude.use('sample'):null}catch(e){}
  try{db=window.claude?await window.claude.use('db'):null;dl=window.claude?await window.claude.use('downloads'):null}catch(e){}
  if(!db){
    if(window.claude){loadErr='سجّل الدخول بحساب له صلاحية التعديل لعرض البيانات.'}
    else{try{Object.assign(D,JSON.parse(localStorage.getItem('atyaf-pos'))||{})}catch(e){}ready=true}
    return paint()}"""

new_boot = """async function boot(){
  paint();
  let loaded=null;
  try{loaded=JSON.parse(localStorage.getItem('atyaf-pos'))}catch(e){}
  if(!loaded||Object.keys(loaded).every(k=>!loaded[k]||Object.keys(loaded[k]).length===0)){
    loaded=window.INITIAL_DATA||{};
    try{localStorage.setItem('atyaf-pos',JSON.stringify(loaded))}catch(e){}
  }
  Object.assign(D,loaded);
  ready=true;
  return paint();"""

if old_boot not in html:
    raise SystemExit("boot() signature not found; aborting")
html = html.replace(old_boot, new_boot)

# Need to close the function - the original boot had more code after the if.
# Find the rest of boot and wrap it into a never-reached block, or remove it.
# Original continues:
#   const got=new Set(),t=setTimeout(...);
#   COLS.forEach(c=>{ref.onSnapshot...})}
# Our new_boot ends with 'return paint();' — we need to keep valid JS, so
# everything until the matching '})}' of the boot function must go.
# Easiest: find the next occurrence of unclosed onSnapshot block and replace.
remove_block = """  const got=new Set(),t=setTimeout(()=>{if(!ready){loadErr='تعذّر الوصول للبيانات حالياً.';paint()}},10000);
  COLS.forEach(c=>{const ref=db.collection(`pos/main/${c}`).orderBy('ts','desc').limit(c==='log'?500:1000);
    ref.onSnapshot(s=>{D[c]=unpack(c,s.docs);got.add(c);
      if(got.size===COLS.length){ready=true;loadErr='';clearTimeout(t)}paint()},
      ()=>{loadErr='لا تملك صلاحية عرض هذه البيانات.';paint()})})}"""

replacement = "}"
if remove_block not in html:
    raise SystemExit("onSnapshot block not found; aborting")
html = html.replace(remove_block, replacement)

# 2. Make put/del/download work without db (db is always null now).
# put: `if(db){...}else saveLocal();paint();return true` is already fine - db is null.
# del: same.
# But line 449 and 724 use window.claude for downloads. Replace with direct download.
# Line 449: `else if(!window.claude){const a=document.createElement('a')...}` — the
# `else` depends on a prior if(dl). Since dl will never be set, we actually want
# the else branch to always run. The code is:
#   function download(name,blob){
#     if(dl){dl.save(name,blob)}
#     else if(!window.claude){const a=...a.click()}
#   }
# With window.claude undefined, the else-if condition is true, so it works as-is.

# 3. Inject INITIAL_DATA script before the main app script.
#    Look for first <script> opening the SPA logic. We'll just insert right before </head>.
inject = f"<script>window.INITIAL_DATA={json.dumps(D_init, ensure_ascii=False)};</script>\n"
if '</head>' not in html:
    raise SystemExit('</head> not found')
html = html.replace('</head>', inject + '</head>', 1)

# 4. Strip any Claude branding. Look for 'claude' mentions outside code.
# The arabic text shouldn't mention Claude, but let's double-check:
cl_matches = re.findall(r'(?i)claude', html)
print(f"'claude' occurrences in HTML: {len(cl_matches)}")
# Keep them: window.claude references are inert now but harmless.
# User-visible strings: let's check for any.

OUT.write_text(html, encoding='utf-8')
print(f"Wrote {OUT} ({OUT.stat().st_size // 1024} KB)")
