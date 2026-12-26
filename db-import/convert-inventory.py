import csv, json, os, hashlib, time

LABELS_SET = {'متوفر الآن', 'نفذت الكمية', 'صدر حديثاً', 'ثنائي اللغة'}
OUT = '/home/user/atyaf-inventory/db-import/items'
os.makedirs(OUT, exist_ok=True)

def uid(title, i):
    h = hashlib.md5(f"{title}-{i}".encode()).hexdigest()[:12]
    return f"inv_{h}"

def num(v):
    try:
        return float(v) if '.' in v else int(v)
    except:
        return 0

with open('/root/.claude/uploads/587c4d9d-061e-5c73-a879-c0d73f178bbe/c97f74a8-inventory.csv', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    for i, row in enumerate(reader):
        title = row['العنوان'].strip()
        if not title:
            continue
        labels_raw = row.get('الملصقات', '').strip()
        labels = [x.strip() for x in labels_raw.split('|') if x.strip() in LABELS_SET] if labels_raw else []

        doc = {
            'id': uid(title, i),
            'ts': 1700000000000 + i * 1000,
            'title': title,
            'author': row.get('المؤلف', '').strip(),
            'source': row.get('الجهة المقدمة', '').strip(),
            'category': row.get('التصنيف', '').strip(),
            'price': num(row.get('سعر البيع', '0')),
            'cost': num(row.get('التكلفة', '0')),
            'sold': num(row.get('النسخ المباعة', '0')),
            'stock': num(row.get('النسخ المتبقية', '0')),
            'min': 0,
            'recv': num(row.get('النسخ المستلمة', '0')),
        }
        if labels:
            doc['labels'] = labels

        path = os.path.join(OUT, f"{doc['id']}.json")
        with open(path, 'w', encoding='utf-8') as out:
            json.dump(doc, out, ensure_ascii=False)

print(f"Wrote {i+1} item files")
