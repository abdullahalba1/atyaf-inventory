import json, os, hashlib

OUT = '/home/user/atyaf-inventory/db-import/production'
os.makedirs(OUT, exist_ok=True)

data = [
    {
        "title": "عبق الأحساء",
        "proofAmount": 150, "proof": "منجز", "design": "منجز", "layout": "منجز",
        "permitAmount": 300, "permit": "منجز", "deposit": "منجز",
        "formatAmount": 600, "costPaid": "مسدد",
        "copies": 50, "printAmount": 650, "printing": "تمت طباعة الكمية",
        "received": "2026-09-28", "printPaid": "مسدد", "publish": "منجز",
        "notes": "لا يوجد"
    },
    {
        "title": "أبي",
        "proofAmount": 150, "proof": "منجز", "design": "منجز", "layout": "منجز",
        "permitAmount": 300, "permit": "منجز", "deposit": "منجز",
        "formatAmount": 400, "costPaid": "مسدد",
        "copies": 50, "printAmount": 550, "printing": "تمت طباعة الكمية",
        "received": "2026-11-07", "printPaid": "مسدد", "publish": "منجز",
        "notes": "لا يوجد"
    },
    {
        "title": "روبو",
        "proofAmount": 0, "proof": "منجز", "design": "منجز", "layout": "منجز",
        "permitAmount": 300, "permit": "منجز", "deposit": "منجز",
        "formatAmount": 1000, "costPaid": "مسدد",
        "copies": 200, "printAmount": 5500, "printing": "تمت طباعة الكمية",
        "received": "2026-11-13", "printPaid": "مسدد", "publish": "منجز",
        "notes": "عدم وجود تدقيق"
    },
    {
        "title": "مذكرات معلم",
        "proofAmount": 180, "proof": "منجز", "design": "منجز", "layout": "منجز",
        "permitAmount": 300, "permit": "منجز", "deposit": "منجز",
        "formatAmount": 450, "costPaid": "مسدد",
        "copies": 50, "printAmount": 650, "printing": "تمت طباعة الكمية",
        "received": "2026-12-07", "printPaid": "مسدد", "publish": "منجز",
        "notes": "لا يوجد"
    },
    {
        "title": "الصمت القاتل",
        "proofAmount": 0, "proof": "منجز", "design": "منجز", "layout": "منجز",
        "permitAmount": 300, "permit": "لم يبدأ", "deposit": "قيد العمل",
        "formatAmount": 1200, "costPaid": "مسدد",
        "copies": 60, "printAmount": 0, "printing": "لم تبدأ",
        "received": "", "printPaid": "لم يسدد", "publish": "لم يبدأ",
        "notes": ""
    },
]

for i, item in enumerate(data):
    h = hashlib.md5(f"prod-{item['title']}-{i}".encode()).hexdigest()[:12]
    doc = {
        'id': f'prod_{h}',
        'ts': 1700200000000 + i * 1000,
        **item
    }
    with open(os.path.join(OUT, f"{doc['id']}.json"), 'w', encoding='utf-8') as f:
        json.dump(doc, f, ensure_ascii=False)

print(f"Wrote {len(data)} production files")
