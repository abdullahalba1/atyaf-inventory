#!/usr/bin/env python3
"""Build initial data bundle + copy images for standalone Electron app."""
import json, os, shutil, re
from pathlib import Path

ROOT = Path('/home/user/atyaf-inventory')
BUILD = ROOT / 'standalone-build'
DATA_DIR = BUILD / 'data'
OUT_IMG = BUILD / 'img'
SRC_IMG1 = ROOT / 'img'
SRC_IMG2 = ROOT / 'img2'

OUT_IMG.mkdir(exist_ok=True)

# Build map: inv_id -> local filename (relative path like img/inv_xxx.jpg)
local_map = {}
for src in [SRC_IMG1, SRC_IMG2]:
    for f in src.iterdir():
        if f.is_file():
            stem = f.stem  # inv_xxx
            if stem.startswith('inv_'):
                # prefer img2 (originals) if img1 already set
                local_map[stem] = f

print(f"Found {len(local_map)} local image files")

# Load each collection JSONL
collections = {}
for name in ['items', 'sales', 'orders', 'used', 'production', 'contracts',
             'licenses', 'expenses', 'providers', 'withdrawals', 'customers',
             'held', 'log', 'config', 'news']:
    path = DATA_DIR / f'{name}.jsonl'
    rows = []
    if path.exists():
        for line in path.read_text(encoding='utf-8').splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                data = obj.get('data', {})
                rows.append(data)
            except Exception as e:
                pass
    collections[name] = rows
    print(f"  {name}: {len(rows)} rows")

# Replace /_blob/ img URLs with local img/inv_xxx.ext paths
# and copy the file into OUT_IMG
copied = 0
missing_img = 0
for item in collections.get('items', []):
    inv_id = item.get('id', '')
    img = item.get('img', '')
    if img and img.startswith('/_blob/'):
        # find local file by inv_id
        src = local_map.get(inv_id)
        if src:
            dst = OUT_IMG / src.name
            if not dst.exists():
                shutil.copy2(src, dst)
                copied += 1
            item['img'] = f'img/{src.name}'
        else:
            # no local file, blank out the image
            item['img'] = ''
            missing_img += 1

# Also check items with other img forms (data: URLs stay)
print(f"Copied {copied} images to {OUT_IMG}, {missing_img} items had no local file")

# Convert config list to object keyed by id (the app stores config as dict)
config_map = {}
for row in collections.get('config', []):
    if 'id' in row:
        config_map[row['id']] = row

# Write initial-data.json
out = BUILD / 'initial-data.json'
payload = {k: v for k, v in collections.items()}
payload['config'] = config_map  # flatten config to object
out.write_text(json.dumps(payload, ensure_ascii=False), encoding='utf-8')
print(f"Wrote {out} ({out.stat().st_size // 1024} KB)")
print(f"Images in {OUT_IMG}: {len(list(OUT_IMG.iterdir()))}")
