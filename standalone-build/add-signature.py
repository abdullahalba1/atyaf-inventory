#!/usr/bin/env python3
"""Inject default stamp/signature image into all index.html copies."""
import base64, re, sys
from pathlib import Path

SIG_PATH = Path('/tmp/sig-small.png')
b64 = base64.b64encode(SIG_PATH.read_bytes()).decode()
sig_const = f"const SIG_DOC='data:image/png;base64,{b64}';\n"

TARGETS = [
    Path('/home/user/atyaf-inventory/index.html'),
    Path('/home/user/atyaf-inventory/standalone-build/index.html'),
    Path('/home/user/atyaf-inventory/standalone-build/pwa/index.html'),
]

OLD_STAMP = "const stamp=c.stamp!==false&&D.config.stamp?.img?`<img class=\"d-stamp\" src=\"${esc(D.config.stamp.img)}\" alt=\"ختم الدار\">`:'<div class=\"d-nostamp\"></div>';"
NEW_STAMP = "const stamp=c.stamp!==false?`<img class=\"d-stamp\" src=\"${esc(D.config.stamp?.img||SIG_DOC)}\" alt=\"ختم الدار\">`:'<div class=\"d-nostamp\"></div>';"

MARKER = "const logoSrc=()=>LOGODOC;"

for p in TARGETS:
    s = p.read_text(encoding='utf-8')
    if 'const SIG_DOC=' not in s:
        if MARKER not in s:
            print(f"SKIP {p}: marker not found"); continue
        s = s.replace(MARKER, sig_const + MARKER, 1)
    if OLD_STAMP in s:
        s = s.replace(OLD_STAMP, NEW_STAMP, 1)
    elif NEW_STAMP in s:
        pass
    else:
        print(f"WARN {p}: stamp line not found"); continue
    p.write_text(s, encoding='utf-8')
    print(f"OK {p} ({p.stat().st_size//1024} KB)")
