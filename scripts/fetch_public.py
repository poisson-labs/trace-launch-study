"""Fetch the two sets this repository reads from their public homes, pinned by commit and
checked by sha256, into public/.

- The tau2 R.1 pair: the two run folders of github.com/poisson-labs/same-run-twice at commit
  f50f7a0. That repository's runs/SHA256SUMS lists the sha256 of all 402 run files; its own
  sha256 is pinned here, and every file is checked against it.
- The Tasks calibration card v2: calibration/gpt-5-nano-2025-08-07/episodes.jsonl of
  github.com/poisson-labs/tasks at commit befe30a, checked against its pinned sha256.

Needs git and network access. Exits non-zero, and says why, on any mismatch.

Usage: python scripts/fetch_public.py [DEST]   (default DEST: public)
"""

from __future__ import annotations

import hashlib
import subprocess
import sys
import urllib.request
from pathlib import Path

R1_REPO = "https://github.com/poisson-labs/same-run-twice.git"
R1_COMMIT = "f50f7a098b5ac699a47c8f2920b264f04583e8a3"
R1_SUMS_SHA256 = "c9e28b36a3684d749ed58453684e9a5b682ee4a81d890a9c3ba31952d6f3ff02"
R1_RUNS = ("20260915T210140Z-4847", "20260915T211148Z-965d")

CARD_COMMIT = "befe30add77ec3992e15cb76c455888654ad348a"
CARD_PATH = "calibration/gpt-5-nano-2025-08-07/episodes.jsonl"
CARD_URL = f"https://raw.githubusercontent.com/poisson-labs/tasks/{CARD_COMMIT}/{CARD_PATH}"
CARD_SHA256 = "0f884a2929c015b26889c1be146093bae05fae1bf5ff860a2fe0c29b9fbddf39"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def git(*args: str) -> None:
    subprocess.run(["git", *args], check=True)


def fetch_r1(dest: Path) -> None:
    repo = dest / "same-run-twice"
    if not repo.exists():
        git("clone", "--quiet", "--no-checkout", R1_REPO, str(repo))
    git("-C", str(repo), "-c", "advice.detachedHead=false", "checkout", "--quiet", R1_COMMIT)
    runs = repo / "runs"
    sums = runs / "SHA256SUMS"
    if sha256(sums) != R1_SUMS_SHA256:
        raise SystemExit(f"{sums}: sha256 differs from the pinned list")
    listed = {}
    for line in sums.read_text().splitlines():
        digest, name = line.split("  ", 1)
        listed[name] = digest
    for name, digest in listed.items():
        if sha256(runs / name) != digest:
            raise SystemExit(f"{runs / name}: sha256 differs from the pinned list")
    held = {str(p.relative_to(runs)) for run in R1_RUNS for p in (runs / run).rglob("*") if p.is_file()}
    if held != set(listed):
        raise SystemExit(f"{runs}: the run folders do not hold exactly the listed files")
    print(f"tau2 R.1 pair: {len(listed)} files match, {runs}")


def fetch_card(dest: Path) -> None:
    out = dest / "calibration" / "episodes.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    if not out.exists():
        with urllib.request.urlopen(CARD_URL) as r:
            out.write_bytes(r.read())
    if sha256(out) != CARD_SHA256:
        raise SystemExit(f"{out}: sha256 differs from the pinned value")
    print(f"calibration card v2: sha256 matches, {out}")


def main(argv: list[str]) -> int:
    dest = Path(argv[0] if argv else "public")
    dest.mkdir(parents=True, exist_ok=True)
    fetch_r1(dest)
    fetch_card(dest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
