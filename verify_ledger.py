import hashlib, json, pathlib, sys

ledger = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "demo_proof_ledger.jsonl")
if not ledger.exists():
    print(f"VERDICT=FAIL REASON=MISSING_FILE FILE={ledger}", file=sys.stderr)
    raise SystemExit(1)

raw = ledger.read_bytes()
digest = hashlib.sha256(raw).hexdigest()
print(f"File: {ledger.name}\nSHA-256: sha256:{digest}\n" + "-" * 60)

rows, prev_hash, checked_links, faults = [], None, 0, []
for i, line in enumerate(raw.decode("utf-8-sig").splitlines(), 1):
    if not line.strip():
        continue
    try:
        row = json.loads(line)
    except json.JSONDecodeError as exc:
        faults.append(f"row {i}: invalid JSON ({exc})")
        continue
    for req in ("decision", "policy_code", "policy_version", "audit_id"):
        if not row.get(req):
            faults.append(f"row {i}: missing {req}")
    ph = row.get("prev_hash")
    if ph is not None and prev_hash is not None and ph != prev_hash:
        checked_links += 1
        faults.append(f"row {i}: prev_hash mismatch")
    elif ph is not None:
        checked_links += 1
    prev_hash = row.get("row_hash") or prev_hash
    rows.append((i, row))
    print(f"[{i}] {str(row.get('decision','')):5s} | policy={row.get('policy_code')} ({row.get('policy_version')}) | audit_id={row.get('audit_id')} | row_hash={str(row.get('row_hash',''))[:16]}...")

print("-" * 60)
links_label = f"{checked_links}" if checked_links > 0 else "0_IN_FIXTURE"
if not rows or faults:
    reason = "EMPTY_LEDGER" if not rows else "; ".join(faults)
    print(f"VERDICT=FAIL ROWS={len(rows)} CHAIN_LINKS={links_label} REASON={reason}")
    raise SystemExit(1)
print(f"VERDICT=PASS ROWS={len(rows)} CHAIN_LINKS={links_label} SHA256={digest[:16]}")