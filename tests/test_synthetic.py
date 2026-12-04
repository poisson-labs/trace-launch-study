"""The synthetic half, rerun from a clean clone: the stored runs and the study's files intact,
the four pairs, the synthetic control row and the 200 null pairs rerun to the committed outputs
byte for byte, and every synthetic figure in the post checked. Reads stored runs only."""

from __future__ import annotations

import filecmp
import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = ROOT / "results" / "expected" / "synthetic"
OUT = ROOT / "out"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _check_sums(folder: Path, count: int) -> None:
    listed = {}
    for line in (folder / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split("  ", 1)
        listed[name] = digest
    held = {str(p.relative_to(folder)) for p in folder.rglob("*") if p.is_file() and p.name != "SHA256SUMS"}
    assert held == set(listed)
    assert len(listed) == count
    for name, digest in listed.items():
        assert _sha256(folder / name) == digest, name


def test_synthetic_runs_and_study_files_match_their_checksums() -> None:
    # 6 main runs (21 files), 200 null pairs (400 runs, 2,000 files), the run ids and the pair list.
    _check_sums(ROOT / "synthetic", 2023)
    _check_sums(ROOT / "study", 17)


def test_synthetic_rerun_reproduces_the_committed_outputs_and_the_post() -> None:
    trace = shutil.which("poisson-trace", path=str(Path(sys.executable).parent)) or "poisson-trace"
    if (OUT / "synthetic").exists():
        shutil.rmtree(OUT / "synthetic")
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PY": sys.executable, "TRACE": trace, "OUT": "out"}
    run = subprocess.run(
        ["bash", "scripts/synthetic.sh"], cwd=ROOT, env=env, capture_output=True, text=True, check=False
    )
    assert run.returncode == 0, run.stdout + run.stderr

    written_dir = OUT / "synthetic"
    expected = sorted(str(p.relative_to(EXPECTED)) for p in EXPECTED.rglob("*") if p.is_file())
    written = sorted(str(p.relative_to(written_dir)) for p in written_dir.rglob("*") if p.is_file())
    assert written == expected
    differ = [n for n in expected if not filecmp.cmp(EXPECTED / n, written_dir / n, shallow=False)]
    assert differ == []

    check = subprocess.run(
        [sys.executable, "scripts/check_synthetic.py", "out"],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert check.returncode == 0, check.stdout + check.stderr
    assert "0 unexpected" in check.stdout
