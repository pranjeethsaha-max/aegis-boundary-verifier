import hashlib, json, pathlib

ledger = pathlib.Path("demo_proof_ledger.jsonl")
raw = ledger.read_bytes()
digest = hashlib.sha256(raw).hexdigest()

print(f"File: {ledger.name}")
print(f"SHA-256: sha256:{digest}")
print("-" * 60)

for i, line in enumerate(ledger.read_text(encoding="utf-8-sig").splitlines(), 1):
    if not line.strip():
        continue
    row = json.loads(line)
    print(f"[{i}] {row.get('decision'):5s} | policy={row.get('policy_code')} ({row.get('policy_version')}) | audit_id={row.get('audit_id')} | row_hash={row.get('row_hash')[:16]}...")
