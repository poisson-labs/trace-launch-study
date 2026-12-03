"""Summarise the false-alarm pairs file: the count called different, the observed rate with
its Wilson 95% interval, an exact two-sided binomial p-value against 0.05 (reported, not the
scoring rule), the count too small to tell, the detection-limit range, the p-value histogram
in 20 bins, the per-step false-alarm count (any step with q < 0.05), and completeness.

Usage: fa_summary.py PAIRS_JSONL   -> prints one JSON object
"""

from __future__ import annotations

import json
import math
import sys
from collections import Counter

from scipy.stats import binomtest

rows = [json.loads(line) for line in open(sys.argv[1]) if line.strip()]
n = len(rows)
k = sum(1 for r in rows if r["verdict"] == "different")


def wilson(k, n, z=1.959964):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


lo, hi = wilson(k, n)
bins = [0] * 20
for r in rows:
    bins[min(19, int(r["p"] * 20))] += 1
out = {
    "pairs": n,
    "complete": sum(1 for r in rows if r["complete"]),
    "called_different": k,
    "rate": k / n,
    "wilson95": [lo, hi],
    "interval_contains_0_05": lo <= 0.05 <= hi,
    "exact_binomial_two_sided_p_vs_0_05": binomtest(k, n, 0.05).pvalue,
    "too_small_to_tell": sum(1 for r in rows if r["verdict"] == "too small to tell"),
    "no_significant_difference": sum(1 for r in rows if r["verdict"] == "no significant difference"),
    "mde_hazard_ratio_min_max": [min(r["mde_hazard_ratio"] for r in rows), max(r["mde_hazard_ratio"] for r in rows)],
    "p_histogram_20_bins": bins,
    "per_step_any_q_below_0_05": sum(1 for r in rows if any(c["q"] < 0.05 for c in r["per_cause"])),
    "per_step_false_alarms_by_step": dict(Counter(c["cause"] for r in rows for c in r["per_cause"] if c["q"] < 0.05)),
    "deaths_a_mean": sum(r["died_a"] for r in rows) / n,
    "deaths_b_mean": sum(r["died_b"] for r in rows) / n,
    "seconds_per_pair_mean": sum(r["seconds"] for r in rows) / n,
    "pairs_called_different": [{"pair": r["pair"], "a": r["a"], "b": r["b"], "p": r["p"]} for r in rows if r["verdict"] == "different"],
}
print(json.dumps(out, indent=1))
