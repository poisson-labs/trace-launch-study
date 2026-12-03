"""The rerun from a clean clone: stored runs intact, the public sets fetched and checked, the
analysis rerun to the committed outputs byte for byte, and every real-data number in the post
checked. Needs git, bash and network access (for scripts/fetch_public.py)."""

from __future__ import annotations

import filecmp
import hashlib
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = ROOT / "results" / "expected"
OUT = ROOT / "out"
# The folders scripts/rerun.sh writes; scripts/control.sh and scripts/synthetic.sh write the others.
REAL_SETS = {"tau2-r1", "tau2-t4a", "humaneval", "calibration"}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _run(*args: str, **env: str) -> subprocess.CompletedProcess[str]:
    full = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", **env}
    return subprocess.run(args, cwd=ROOT, env=full, capture_output=True, text=True, check=False)


def test_stored_runs_match_their_checksums() -> None:
    listed = {}
    for line in (ROOT / "runs" / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split("  ", 1)
        listed[name] = digest
    held = {
        str(p.relative_to(ROOT / "runs"))
        for p in (ROOT / "runs").rglob("*")
        if p.is_file() and p.name != "SHA256SUMS"
    }
    assert held == set(listed)
    assert len(listed) == 2536
    for name, digest in listed.items():
        assert _sha256(ROOT / "runs" / name) == digest, name


def test_rerun_reproduces_the_committed_outputs_and_the_post() -> None:
    fetched = _run(sys.executable, "scripts/fetch_public.py")
    assert fetched.returncode == 0, fetched.stdout + fetched.stderr

    trace = shutil.which("poisson-trace", path=str(Path(sys.executable).parent)) or "poisson-trace"
    if OUT.exists():
        shutil.rmtree(OUT)
    rerun = _run("bash", "scripts/rerun.sh", PY=sys.executable, TRACE=trace, OUT="out")
    assert rerun.returncode == 0, rerun.stdout + rerun.stderr

    expected = sorted(
        str(p.relative_to(EXPECTED))
        for p in EXPECTED.rglob("*")
        if p.is_file() and p.relative_to(EXPECTED).parts[0] in REAL_SETS
    )
    written = sorted(str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file())
    assert written == expected
    differ = [name for name in expected if not filecmp.cmp(EXPECTED / name, OUT / name, shallow=False)]
    assert differ == []

    check = _run(sys.executable, "scripts/check_numbers.py", "out")
    assert check.returncode == 0, check.stdout + check.stderr
    assert "0 unexpected" in check.stdout


def test_no_local_paths_in_text_files() -> None:
    # Built from parts so that this file does not match itself.
    pattern = re.compile("|".join(["/" + "Users/", "/" + "home/", "C:" + r"\\" + "Users"]))
    skip = {".git", ".venv", "runs", "public", "out"}
    hits = []
    for p in ROOT.rglob("*"):
        if not p.is_file() or skip & set(p.relative_to(ROOT).parts):
            continue
        try:
            text = p.read_text()
        except UnicodeDecodeError:
            continue
        if pattern.search(text):
            hits.append(str(p.relative_to(ROOT)))
    assert hits == []
