import json
import hashlib
import os

manifest_path = os.path.join('data', 'manifests', 'sources_manifest.json')
with open(manifest_path, 'r', encoding='utf-8') as f:
    manifest = json.load(f)

print("=" * 75)
print("HISTORICAL DATA PROVENANCE & SHA-256 INTEGRITY VERIFICATION REPORT")
print("=" * 75)

for item in manifest:
    sid = item.get('source_id')
    fn = item.get('filename')
    expected_hash = item.get('sha256_checksum')
    cat = item.get('category')
    pub = item.get('publisher')
    
    print(f"Source ID: {sid}")
    print(f"  Category:  {cat}")
    print(f"  Publisher: {pub}")
    
    if fn and expected_hash:
        raw_path = os.path.join('data', 'raw', fn)
        if os.path.exists(raw_path):
            file_bytes = open(raw_path, 'rb').read()
            actual_hash = hashlib.sha256(file_bytes).hexdigest()
            is_match = (actual_hash.lower() == expected_hash.lower())
            print(f"  File:      {raw_path} ({len(file_bytes):,} bytes)")
            print(f"  Expected:  {expected_hash}")
            print(f"  Actual:    {actual_hash}")
            print(f"  Checksum:  {'VERIFIED EXACT MATCH' if is_match else 'CHECKSUM MISMATCH'}")
        else:
            print(f"  File:      MISSING at {raw_path}")
    else:
        print(f"  Status:    {item.get('status')} ({item.get('notes')})")
    print("-" * 75)
