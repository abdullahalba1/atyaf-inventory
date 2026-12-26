import os, json

def list_batches(folder, collection, batch_size=50):
    files = sorted(os.listdir(folder))
    batches = []
    for i in range(0, len(files), batch_size):
        batch = []
        for f in files[i:i+batch_size]:
            path = os.path.join(folder, f)
            with open(path, encoding='utf-8') as fh:
                doc = json.load(fh)
            doc_id = doc['id']
            batch.append({
                'op': 'set',
                'path': f'pos/main/{collection}/{doc_id}',
                'file_path': os.path.abspath(path)
            })
        batches.append(batch)
    return batches

collections = [
    ('items', '/home/user/atyaf-inventory/db-import/items'),
    ('used', '/home/user/atyaf-inventory/db-import/used'),
    ('production', '/home/user/atyaf-inventory/db-import/production'),
    ('sales', '/home/user/atyaf-inventory/db-import/sales'),
]

for col, folder in collections:
    batches = list_batches(folder, col)
    print(f"\n=== {col}: {sum(len(b) for b in batches)} docs in {len(batches)} batches ===")
    for i, batch in enumerate(batches):
        print(f"  Batch {i+1}: {len(batch)} files")
        print(json.dumps(batch[0], ensure_ascii=False)[:200])
