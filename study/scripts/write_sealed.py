"""Write the Trace Launch Study's locked files, once.

Draws, by the operating system's random source (secrets.SystemRandom), the one stage whose
failure rate version B doubles, and the 50 task seeds every arm runs on. Writes:

  trace_launch_study/rates_a.toml   version A: every stage at 0.10
  trace_launch_study/sealed_b.toml  version B: one stage at 0.20, the others at 0.10. SEALED.
  sweeps/small.toml                 the 50 tasks x 2 replicates
  sweeps/large.toml                 the 50 tasks x 40 replicates

Prints digests and structural checks only, never the stage. Refuses to overwrite an existing
file, so it cannot re-draw in place.

Usage: write_sealed.py STUDY_DIR
"""

from __future__ import annotations

import hashlib
import secrets
import sys
import tomllib
from pathlib import Path

STUDY = Path(sys.argv[1]).resolve()
PACKAGE = STUDY / "trace_launch_study"
SWEEPS = STUDY / "sweeps"
STAGES = ("review", "sample", "measure")
BASE, DOUBLED = "0.10", "0.20"
TASKS = 50
R_SMALL, R_LARGE = 2, 40
GENERATOR_HASH = "9008bbf9a0030afccd250dd0102182916625fef12679829938ace641802ddad6"

HEADER_A = (
    "# Version A: the failure rate of each of the three stages of every depth:d3 chain.\n"
    "# Synthetic. Fixed by the Trace Launch Study pre-registration, 2026-09-28. Locked by sha256.\n"
)
HEADER_B = (
    "# Version B: version A with one stage's failure rate doubled. Synthetic, planted by\n"
    "# construction. SEALED: opened after every run of the study has been compared.\n"
    "# Fixed by the Trace Launch Study pre-registration, 2026-09-28. Locked by sha256.\n"
)


def rates(header: str, doubled: str | None) -> str:
    body = "".join(f"{s} = {DOUBLED if s == doubled else BASE}\n" for s in STAGES)
    return header + "\n[stages]\n" + body


def sweep(replicates: int, tasks: list[int], name: str) -> str:
    values = ", ".join(str(t) for t in tasks)
    return (
        f"# The Trace Launch Study's {name} sweep: {TASKS} tasks x {replicates} replicates per arm.\n"
        "# Fixed by the pre-registration, 2026-09-28. The task axis holds Tasks' task seeds; every\n"
        "# other axis is a single value the target checks. No [capture], [chaos] or [declare].\n"
        'target_id = "tasks-trace-launch-study@v1"\n'
        't_unit = "turns"\n'
        f"replicates = {replicates}\n"
        "\n[axes.task]\n"
        'type = "categorical"\n'
        f"values = [{values}]\n"
        "\n[axes.slack]\n"
        'type = "continuous"\n'
        "values = [4]\n"
        "\n[axes.horizon]\n"
        'type = "continuous"\n'
        "values = [8]\n"
        "\n[axes.strictness]\n"
        'type = "categorical"\n'
        'values = ["strict"]\n'
        "\n[axes.generator_hash]\n"
        'type = "categorical"\n'
        f'values = ["{GENERATOR_HASH}"]\n'
    )


rng = secrets.SystemRandom()
doubled = rng.choice(STAGES)
tasks = sorted(rng.sample(range(1, 2**31), TASKS))
files = {
    PACKAGE / "rates_a.toml": rates(HEADER_A, None),
    PACKAGE / "sealed_b.toml": rates(HEADER_B, doubled),
    SWEEPS / "small.toml": sweep(R_SMALL, tasks, "small"),
    SWEEPS / "large.toml": sweep(R_LARGE, tasks, "large"),
}
for path in files:
    if path.exists():
        raise SystemExit(f"{path.name} already exists; refusing to re-draw")
for path, text in files.items():
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
del doubled

# checks, printing nothing that names the stage
a = tomllib.loads((PACKAGE / "rates_a.toml").read_text())["stages"]
b = tomllib.loads((PACKAGE / "sealed_b.toml").read_text())["stages"]
assert tuple(a) == tuple(b) == STAGES
assert all(a[s] == 0.10 for s in STAGES)
changed = [s for s in STAGES if a[s] != b[s]]
assert len(changed) == 1 and b[changed[0]] == 0.20
small = tomllib.loads((SWEEPS / "small.toml").read_text())
large = tomllib.loads((SWEEPS / "large.toml").read_text())
assert small["axes"]["task"]["values"] == large["axes"]["task"]["values"] == tasks
assert len(set(tasks)) == TASKS and small["replicates"] == R_SMALL and large["replicates"] == R_LARGE
print(f"checks: three stages in both rate files, in order; A all {BASE}; exactly one stage of B at")
print(f"        {DOUBLED}; {TASKS} distinct task seeds shared by both sweeps; replicates {R_SMALL} / {R_LARGE}")
for path in files:
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    print(f"{digest}  {path.relative_to(STUDY)}  ({path.stat().st_size} bytes)")
