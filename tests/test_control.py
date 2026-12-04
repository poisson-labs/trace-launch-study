"""The HumanEval pair as a control, checked from a fresh virtualenv: poisson-prove 0.5.0 and
poisson-trace 0.2.0 from PyPI (their dependencies held to requirements.txt), scripts/control.sh
run from the repository root, and every file it writes compared byte for byte with
results/expected/humaneval-control. Needs network access for pip."""

from __future__ import annotations

import filecmp
import os
import shutil
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = ROOT / "results" / "expected" / "humaneval-control"
OUT = ROOT / "out"


def test_control_reproduces_from_a_fresh_virtualenv(tmp_path: Path) -> None:
    env_dir = tmp_path / "venv"
    venv.EnvBuilder(with_pip=True).create(env_dir)
    bin_dir = env_dir / ("Scripts" if sys.platform == "win32" else "bin")
    pip = subprocess.run(
        [
            str(bin_dir / "python"),
            "-m",
            "pip",
            "install",
            "--quiet",
            "--disable-pip-version-check",
            "-c",
            str(ROOT / "requirements.txt"),
            "poisson-prove==0.5.0",
            "poisson-trace==0.2.0",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert pip.returncode == 0, pip.stdout + pip.stderr

    if (OUT / "humaneval-control").exists():
        shutil.rmtree(OUT / "humaneval-control")
    env = {
        **os.environ,
        "PYTHONDONTWRITEBYTECODE": "1",
        "OUT": "out",
        "PROVE": str(bin_dir / "poisson-prove"),
        "TRACE": str(bin_dir / "poisson-trace"),
    }
    run = subprocess.run(
        ["bash", "scripts/control.sh"], cwd=ROOT, env=env, capture_output=True, text=True, check=False
    )
    assert run.returncode == 0, run.stdout + run.stderr

    written_dir = OUT / "humaneval-control"
    expected = sorted(p.name for p in EXPECTED.iterdir() if p.is_file())
    written = sorted(p.name for p in written_dir.iterdir() if p.is_file())
    assert written == expected
    differ = [n for n in expected if not filecmp.cmp(EXPECTED / n, written_dir / n, shallow=False)]
    assert differ == []

    # The line the README cites: one condition flagged, HumanEval/129 at temperature 0.7.
    first = (written_dir / "prove-diff.txt").read_text().splitlines()[0]
    assert first == (
        "higher  failed_assertion: 0 lower, 1 higher · crashed: 0 lower, 0 higher "
        "(paired test on shared seeds)"
    )
    full = (written_dir / "prove-diff-full.txt").read_text()
    flagged = [line for line in full.splitlines() if line.startswith("| ") and "| higher |" in line]
    assert len(flagged) == 1
    assert '"task_id":"HumanEval/129","temperature":0.7' in flagged[0]
