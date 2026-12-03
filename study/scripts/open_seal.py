"""Open the seal, in the pre-registration's order (§10.3): check the sealed file's digest
against the one this script carries from the pre-registration, read the stage whose rate
differs from rates_a.toml, and score prediction 6 against the large and small A vs B per-step
tables already written under evidence/compare/. Run only after every comparison of §6 and
every pair of §8 is on disk.

Usage: open_seal.py STUDY_DIR EVIDENCE_DIR
"""

from __future__ import annotations

import hashlib
import json
import sys
import tomllib
from pathlib import Path

STUDY, EV = Path(sys.argv[1]), Path(sys.argv[2])
SEALED_SHA256 = "a83ebe9cd0c3fa6b7c7e5c7e22d2dc660c93b1b72ac0e33278f093b84fb4d691"

pairs = EV / "false-alarm-pairs.jsonl"
n_pairs = sum(1 for line in pairs.read_text().splitlines() if line.strip())
for name in ("small-A-vs-A2", "small-A-vs-B", "large-A-vs-A2", "large-A-vs-B"):
    assert (EV / "compare" / f"{name}.json").exists(), f"{name} not compared yet"
assert n_pairs >= 200, f"only {n_pairs} false-alarm pairs on disk; the seal stays closed"

sealed = STUDY / "trace_launch_study" / "sealed_b.toml"
found = hashlib.sha256(sealed.read_bytes()).hexdigest()
print(f"sealed_b.toml sha256 {found}")
if found != SEALED_SHA256:
    raise SystemExit("DIGEST MISMATCH: the version B result is void")
print("digest matches the pre-registration; opening")
a = tomllib.loads((STUDY / "trace_launch_study" / "rates_a.toml").read_text())["stages"]
b = tomllib.loads(sealed.read_text())["stages"]
changed = [s for s in a if a[s] != b[s]]
assert len(changed) == 1
stage = changed[0]
print(f"the sealed stage is: {stage} ({a[stage]} -> {b[stage]})")
for size in ("large", "small"):
    per = json.loads((EV / "compare" / f"{size}-A-vs-B.json").read_text())["per_cause"]
    smallest = min(per, key=lambda r: r["q"])
    below = [r["cause"] for r in per if r["q"] < 0.05]
    hit = smallest["cause"] == stage and below == [stage]
    print(f"{size} A vs B per step: smallest q is {smallest['cause']} (q = {smallest['q']:.3g}); q < 0.05: {below}; "
          f"prediction 6 {'HIT' if hit else 'MISS'}" + ("" if size == "large" else " (the small pair was not scored by prediction 6; shown for the record)"))
