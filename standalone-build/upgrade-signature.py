#!/usr/bin/env python3
"""Replace embedded signature with a high-resolution lossless WebP version."""
import base64, re
from pathlib import Path

HQ = Path('/tmp/sig-hq.webp')  # 1200 wide, lossless
b64 = base64.b64encode(HQ.read_bytes()).decode()
new_const = f"const SIG_DOC='data:image/webp;base64,{b64}';"

TARGETS = [
    Path('/home/user/atyaf-inventory/index.html'),
    Path('/home/user/atyaf-inventory/standalone-build/index.html'),
    Path('/home/user/atyaf-inventory/standalone-build/pwa/index.html'),
]

pat = re.compile(r"const SIG_DOC='data:image/[^']+';", re.DOTALL)

for p in TARGETS:
    s = p.read_text(encoding='utf-8')
    if not pat.search(s):
        print(f"SKIP {p}: no SIG_DOC"); continue
    s = pat.sub(new_const, s, count=1)
    p.write_text(s, encoding='utf-8')
    print(f"OK {p} ({p.stat().st_size//1024} KB)")
