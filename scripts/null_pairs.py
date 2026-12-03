"""Trace's comparison on each of the launch study's 200 null pairs, read from the stored runs.

A null pair is two runs of the unchanged version A at the large size (2,000 runs per arm),
each under a fresh salt. The pairs and their order are those in the list the study wrote
while it ran them (synthetic/null-pairs.jsonl, fields "pair", "a" and "b"). Each pair is
compared with the command the study used (study/scripts/false_alarm.py): `compare A B --event
wrong_state --by step --max-mde-hr 1.3 --json`. One JSON line per pair is written to OUT_JSONL
and a summary to OUT_SUMMARY: how many pairs were called different, with the Wilson 95%
interval, an exact two-sided binomial p against 0.05, the counts of the other two verdicts, the
range of the detection limit, the p-values in twenty bins, and how many pairs had some step's
Benjamini-Hochberg q below 0.05.

Usage: null_pairs.py PAIRS_JSONL STORE TRACE OUT_JSONL OUT_SUMMARY
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
from collections import Counter
from pathlib import Path

from scipy.stats import binomtest


def wilson(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def compare(trace: str, store: str, a: str, b: str) -> tuple[dict, int]:
    cmd = [
        trace,
        "compare",
        a,
        b,
        "--store",
        store,
        "--event",
        "wrong_state",
        "--by",
        "step",
        "--max-mde-hr",
        "1.3",
        "--json",
    ]
    out = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if out.returncode not in (0, 2):
        raise SystemExit(f"compare refused ({out.returncode}): {out.stdout}{out.stderr}")
    return json.loads(out.stdout), out.returncode


def main(argv: list[str]) -> int:
    pairs_path, store, trace, out_jsonl, out_summary = argv
    pairs = [json.loads(line) for line in Path(pairs_path).read_text().splitlines() if line.strip()]
    rows = []
    for pair in pairs:
        result, code = compare(trace, store, pair["a"], pair["b"])
        c = result["comparison"]
        rows.append(
            {
                "pair": pair["pair"],
                "a": pair["a"],
                "b": pair["b"],
                "exit": code,
                "cells": c["cells"],
                "observed_a": c["observed_a"],
                "expected_a": c["expected_a"],
                "variance": c["variance"],
                "statistic": c["statistic"],
                "p": c["p"],
                "mde_hazard_ratio": c["mde_hazard_ratio"],
                "verdict": c["verdict"],
                "died_a": result["runs"]["a"]["placement"]["died"],
                "died_b": result["runs"]["b"]["placement"]["died"],
                "placed_a": result["runs"]["a"]["placement"]["placed"],
                "placed_b": result["runs"]["b"]["placement"]["placed"],
                "per_cause": [{"cause": r["cause"], "p": r["p"], "q": r["q"]} for r in result["per_cause"]],
            }
        )
    Path(out_jsonl).write_text("".join(json.dumps(r) + "\n" for r in rows))

    n = len(rows)
    k = sum(1 for r in rows if r["verdict"] == "different")
    lo, hi = wilson(k, n)
    bins = [0] * 20
    for r in rows:
        bins[min(19, int(r["p"] * 20))] += 1
    summary = {
        "pairs": n,
        "called_different": k,
        "rate": k / n,
        "wilson95": [lo, hi],
        "interval_contains_0_05": lo <= 0.05 <= hi,
        "exact_binomial_two_sided_p_vs_0_05": binomtest(k, n, 0.05).pvalue,
        "too_small_to_tell": sum(1 for r in rows if r["verdict"] == "too small to tell"),
        "no_significant_difference": sum(1 for r in rows if r["verdict"] == "no significant difference"),
        "mde_hazard_ratio_min_max": [
            min(r["mde_hazard_ratio"] for r in rows),
            max(r["mde_hazard_ratio"] for r in rows),
        ],
        "p_histogram_20_bins": bins,
        "per_step_any_q_below_0_05": sum(1 for r in rows if any(c["q"] < 0.05 for c in r["per_cause"])),
        "per_step_q_below_0_05_by_step": dict(
            sorted(Counter(c["cause"] for r in rows for c in r["per_cause"] if c["q"] < 0.05).items())
        ),
        "deaths_a_mean": sum(r["died_a"] for r in rows) / n,
        "deaths_b_mean": sum(r["died_b"] for r in rows) / n,
        "pairs_called_different": [
            {"pair": r["pair"], "a": r["a"], "b": r["b"], "p": r["p"]}
            for r in rows
            if r["verdict"] == "different"
        ],
    }
    Path(out_summary).write_text(json.dumps(summary, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
