import os, json

def gen(folder, collection, batch_size=50):
    files = sorted(os.listdir(folder))
    batches = []
    for i in range(0, len(files), batch_size):
        batch = []
        for f in files[i:i+batch_size]:
            path = os.path.abspath(os.path.join(folder, f))
            with open(path, encoding='utf-8') as fh:
                doc = json.load(fh)
            batch.append({
                'op': 'set',
                'path': f'pos/main/{collection}/{doc["id"]}',
                'file_path': path
            })
        batches.append(batch)
    return batches

all_batches = []
for col, folder in [
    ('production', '/home/user/atyaf-inventory/db-import/production'),
    ('used', '/home/user/atyaf-inventory/db-import/used'),
    ('sales', '/home/user/atyaf-inventory/db-import/sales'),
    ('items', '/home/user/atyaf-inventory/db-import/items'),
]:
    for batch in gen(folder, col):
        all_batches.append({'collection': col, 'files': batch})

for i, b in enumerate(all_batches):
    with open(f'/home/user/atyaf-inventory/db-import/batch_{i:02d}.json', 'w') as f:
        json.dump(b['files'], f, ensure_ascii=False)
    print(f"batch_{i:02d}.json: {b['collection']} ({len(b['files'])} docs)")

print(f"\nTotal: {len(all_batches)} batches")
