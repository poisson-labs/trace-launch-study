"""The false-alarm check: N independent A vs A' pairs at the large size, each a fresh pair
of Prove sweeps of version A (fresh salt each), compared by Trace. Appends one JSON line per
pair to OUT as it goes, so a stopped run resumes by counting the lines already there. The
pairs are numbered in the order run; nothing is skipped or re-run.

Usage: false_alarm.py N SWEEP_TOML STORE OUT_JSONL [--max-mde MDE] [--max-mde-hr X]
Environment: PROOFLOAD and POISSON_TRACE name the two executables; PYTHONPATH must reach the
study package for Prove's --target import.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

TARGET = "trace_launch_study.registry_a:version_a"


def sweep(proofload: str, spec: str, store: str, max_mde: str) -> str:
    cmd = [proofload, "--store", store, "sweep", spec, "--target", TARGET, "--yes",
           "--max-mde", max_mde, "--batch-size", "500"]
    out = subprocess.run(cmd, capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit(f"sweep failed ({out.returncode}):\n{out.stdout}\n{out.stderr}")
    run_id = [line for line in out.stdout.splitlines() if line.startswith("run_id: ")][-1]
    complete = any(line.strip() == "complete: True" for line in out.stdout.splitlines())
    return run_id.split(": ", 1)[1].strip(), complete


def compare(trace: str, store: str, a: str, b: str, x: str) -> tuple[dict, int]:
    cmd = [trace, "compare", a, b, "--store", store, "--event", "wrong_state", "--by", "step",
           "--max-mde-hr", x, "--json"]
    out = subprocess.run(cmd, capture_output=True, text=True)
    if out.returncode not in (0, 2):
        raise SystemExit(f"compare refused ({out.returncode}): {out.stdout}{out.stderr}")
    return json.loads(out.stdout), out.returncode


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("n", type=int)
    p.add_argument("spec")
    p.add_argument("store")
    p.add_argument("out")
    p.add_argument("--max-mde", required=True)
    p.add_argument("--max-mde-hr", default="1.3")
    ns = p.parse_args()
    proofload = os.environ["PROOFLOAD"]
    trace = os.environ["POISSON_TRACE"]
    out = Path(ns.out)
    done = 0
    if out.exists():
        done = sum(1 for line in out.read_text().splitlines() if line.strip())
    for i in range(done, ns.n):
        t0 = time.time()
        a, ca = sweep(proofload, ns.spec, ns.store, ns.max_mde)
        b, cb = sweep(proofload, ns.spec, ns.store, ns.max_mde)
        result, code = compare(trace, ns.store, a, b, ns.max_mde_hr)
        c = result["comparison"]
        row = {
            "pair": i + 1, "a": a, "b": b, "complete": bool(ca and cb), "exit": code,
            "cells": c["cells"], "observed_a": c["observed_a"], "expected_a": c["expected_a"],
            "variance": c["variance"], "statistic": c["statistic"], "p": c["p"],
            "mde_hazard_ratio": c["mde_hazard_ratio"], "verdict": c["verdict"],
            "died_a": result["runs"]["a"]["placement"]["died"],
            "died_b": result["runs"]["b"]["placement"]["died"],
            "placed_a": result["runs"]["a"]["placement"]["placed"],
            "placed_b": result["runs"]["b"]["placement"]["placed"],
            "per_cause": [
                {"cause": r["cause"], "p": r["p"], "q": r["q"]} for r in result["per_cause"]
            ],
            "seconds": round(time.time() - t0, 2),
        }
        with out.open("a") as fh:
            fh.write(json.dumps(row) + "\n")
        print(f"pair {i + 1}/{ns.n}: {a} vs {b} p={c['p']:.4f} {c['verdict']} ({row['seconds']}s)",
              flush=True)


if __name__ == "__main__":
    main()
