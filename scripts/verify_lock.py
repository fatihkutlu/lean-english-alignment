"""Check the lock that fixes the analysis plan and the analysis code.

1. The SHA-256 hash of analiz_plani_kilit.md must equal the hash recorded in
   lean_nl_proje/kilit.json at the first run of the main stage.
2. Section 10 of the plan records the SHA-256 hash of the source code of the
   17 code cells of Sections 2-5 of the notebook, joined in order with one
   newline between cells. The plan was written while the notebook was in trial
   mode (URETIM_DENEME = 20, i.e. 20 trial translations); the full run sets this
   switch to 0, as the notebook instructs. The script therefore hashes the cells
   twice: as released (full-run setting) and with the switch restored to the
   trial value. The second hash must equal the one recorded in the plan, which
   shows that the switch is the only change.

Usage:  python scripts/verify_lock.py
Requires: the Python standard library only.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLAN = ROOT / "analiz_plani_kilit.md"
LOCK = ROOT / "lean_nl_proje" / "kilit.json"
NB = ROOT / "lean_nl_proje.ipynb"

ok = True

plan_bytes = PLAN.read_bytes()
plan_hash = hashlib.sha256(plan_bytes).hexdigest()
lock = json.loads(LOCK.read_text(encoding="utf-8"))
same = plan_hash == lock["sha256"]
ok &= same
print(f"[{'OK' if same else 'FAIL'}] analysis plan   sha256 {plan_hash}")
print(f"       recorded in kilit.json      {lock['sha256']}  ({lock['zaman']})")

m = re.search(r"SHA-256 özeti: `([0-9a-f]{64})`", plan_bytes.decode("utf-8"))
recorded_code = m.group(1)

cells = json.loads(NB.read_text(encoding="utf-8"))["cells"]
starts = {}
for i, c in enumerate(cells):
    if c["cell_type"] == "markdown":
        first = "".join(c["source"]).lstrip().splitlines()[0]
        mm = re.match(r"##\s+(\d+)\.", first)
        if mm and int(mm.group(1)) not in starts:
            starts[int(mm.group(1))] = i
end = min([v for k, v in starts.items() if k > 5] + [len(cells)])
code = ["".join(c["source"]) for c in cells[starts[2]:end] if c["cell_type"] == "code"]

released = hashlib.sha256("\n".join(code).encode("utf-8")).hexdigest()
switch = re.compile(r"^URETIM_DENEME = 0(\s+#)", re.M)
n_switch = sum(len(switch.findall(s)) for s in code)
trial = [switch.sub(r"URETIM_DENEME = 20\1", s) for s in code]
trial_hash = hashlib.sha256("\n".join(trial).encode("utf-8")).hexdigest()
match = trial_hash == recorded_code
ok &= match and n_switch == 1
print(f"\nSections 2-5 of the notebook: {len(code)} code cells")
print(f"       as released (URETIM_DENEME = 0)   sha256 {released}")
print(f"[{'OK' if match else 'FAIL'}] with URETIM_DENEME = 20           sha256 {trial_hash}")
print(f"       recorded in the plan (Section 10) sha256 {recorded_code}")
print(f"       lines changed by the switch: {n_switch}")

print("\nAll checks passed." if ok else "\nAt least one check FAILED.")
sys.exit(0 if ok else 1)
