#!/usr/bin/env python3
"""Enlarge .d-stamp / .d-nostamp CSS across all index.html copies."""
from pathlib import Path

TARGETS = [
    Path('/home/user/atyaf-inventory/index.html'),
    Path('/home/user/atyaf-inventory/standalone-build/index.html'),
    Path('/home/user/atyaf-inventory/standalone-build/pwa/index.html'),
]

OLD_STAMP = ".d-stamp{display:block;width:180px;height:150px;object-fit:contain;margin-right:auto!important;margin-left:auto!important}"
NEW_STAMP = ".d-stamp{display:block;width:280px;height:230px;object-fit:contain;margin-right:auto!important;margin-left:auto!important}"

OLD_NO = ".d-nostamp{height:150px}"
NEW_NO = ".d-nostamp{height:230px}"

for p in TARGETS:
    s = p.read_text(encoding='utf-8')
    n1 = s.count(OLD_STAMP)
    n2 = s.count(OLD_NO)
    s = s.replace(OLD_STAMP, NEW_STAMP)
    s = s.replace(OLD_NO, NEW_NO)
    p.write_text(s, encoding='utf-8')
    print(f"{p}: stamp x{n1}, nostamp x{n2}")
