import json, pathlib, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent
SCRIPT = ROOT / "verify_ledger.py"
SAMPLE = ROOT / "demo_proof_ledger.jsonl"

ok = subprocess.run([sys.executable, str(SCRIPT), str(SAMPLE)], capture_output=True, text=True)
assert ok.returncode == 0 and "VERDICT=PASS" in ok.stdout, ok.stdout + ok.stderr

with tempfile.TemporaryDirectory() as td:
    bad = pathlib.Path(td) / "tampered.jsonl"
    lines = SAMPLE.read_text(encoding="utf-8-sig").splitlines()
    row = json.loads(lines[-1])
    row["prev_hash"] = "0" * 64
    row["decision"] = ""
    lines[-1] = json.dumps(row)
    bad.write_text("\n".join(lines) + "\n", encoding="utf-8")
    fail = subprocess.run([sys.executable, str(SCRIPT), str(bad)], capture_output=True, text=True)
    assert fail.returncode == 1 and "VERDICT=FAIL" in fail.stdout, fail.stdout + fail.stderr

print("SELF_TEST=PASS (positive + tamper/schema fail-closed)")