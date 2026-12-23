import hashlib, json, pathlib, sys

ledger = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "demo_proof_ledger.jsonl")
if not ledger.exists():
    raise SystemExit(f"Missing ledger file: {ledger}")

raw = ledger.read_bytes()
digest = hashlib.sha256(raw).hexdigest()

print(f"File: {ledger.name}")
print(f"SHA-256: sha256:{digest}")
print("-" * 60)

for i, line in enumerate(raw.decode("utf-8-sig").splitlines(), 1):
    if not line.strip():
        continue
    row = json.loads(line)
    print(
        f"[{i}] {str(row.get('decision', '')):5s} | "
        f"policy={row.get('policy_code')} ({row.get('policy_version')}) | "
        f"audit_id={row.get('audit_id')} | "
        f"row_hash={str(row.get('row_hash', ''))[:16]}..."
    )