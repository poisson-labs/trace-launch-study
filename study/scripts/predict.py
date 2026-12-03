"""Pre-run predictions for the Trace Launch Study, from simulation under the study's own
model (three stages, each failing independently at its rate, censored at step 3 when all
three pass). The test statistics are Trace's own functions, imported from the installed
poisson_trace: the stratified log-rank, and Schoenfeld's minimum detectable hazard ratio.

Usage: predict.py RATES_A_TOML RATES_B_TOML K R_SMALL R_LARGE X [SIMS] [SEED]
Prints, per design (A vs A' and A vs B at both sizes): expected deaths, Trace's minimum
detectable hazard ratio at the expected deaths, the share of simulated designs with p < 0.05,
the verdict shares at --max-mde-hr X, the median implied log hazard ratio (O_A - E_A) / V,
and the naive method's expected "fixed" share on one re-run and within three re-runs.
It prints no stage name and no rate: the sealed file's contents stay sealed. It prints
each file's sha256 so the prediction is tied to the files it read.
"""

from __future__ import annotations

import hashlib
import json
import sys
import tomllib

import numpy as np
from poisson_trace.survival import logrank_stratified, mde_hazard_ratio

STAGES = ("review", "sample", "measure")


def load(path: str) -> tuple[list[float], str]:
    raw = open(path, "rb").read()
    rates = tomllib.loads(raw.decode())["stages"]
    return [float(rates[s]) for s in STAGES], hashlib.sha256(raw).hexdigest()


def episodes(rng: np.random.Generator, rates: list[float], n: int) -> tuple[np.ndarray, np.ndarray]:
    """index in {1,2,3} and died for n episodes."""
    u = rng.random((n, 3))
    fail = u < np.asarray(rates)
    any_fail = fail.any(axis=1)
    first = np.where(any_fail, fail.argmax(axis=1) + 1, 3)
    return first, any_fail


def one_design(rng, rates_a, rates_b, k, r):
    a, b = [], []
    for cell in range(k):
        ia, da = episodes(rng, rates_a, r)
        ib, db = episodes(rng, rates_b, r)
        a.extend((str(cell), int(i), bool(d)) for i, d in zip(ia, da))
        b.extend((str(cell), int(i), bool(d)) for i, d in zip(ib, db))
    lr = logrank_stratified(a, b)
    deaths = sum(x[2] for x in a) + sum(x[2] for x in b)
    share_a = len(a) / (len(a) + len(b))
    mde = mde_hazard_ratio(deaths, share_a)
    implied = (lr.observed_a - lr.expected_a) / lr.variance if lr.variance > 0 else float("nan")
    return lr.p, deaths, mde, implied


def summarise(name, rng, rates_a, rates_b, k, r, x, sims):
    ps, deaths, mdes, implied = zip(*(one_design(rng, rates_a, rates_b, k, r) for _ in range(sims)))
    ps, mdes, implied = np.array(ps), np.array(mdes), np.array(implied)
    different = ps < 0.05
    too_small = (~different) & (mdes > x)
    nsd = (~different) & (mdes <= x)
    return {
        "design": name, "cells": k, "replicates": r, "episodes_per_arm": k * r,
        "expected_deaths": float(np.mean(deaths)),
        "mde_hazard_ratio_median": float(np.median(mdes)),
        "mde_hazard_ratio_p5_p95": [float(np.percentile(mdes, 5)), float(np.percentile(mdes, 95))],
        "share_p_below_0_05": float(different.mean()),
        "share_too_small_to_tell": float(too_small.mean()),
        "share_no_significant_difference": float(nsd.mean()),
        "implied_ln_hr_median": float(np.nanmedian(implied)),
        "implied_hr_median": float(np.exp(np.nanmedian(implied))),
    }


def main(argv):
    a_path, b_path, k, r_small, r_large, x = argv[:6]
    sims = int(argv[6]) if len(argv) > 6 else 1000
    seed = int(argv[7]) if len(argv) > 7 else 0
    k, r_small, r_large, x = int(k), int(r_small), int(r_large), float(x)
    rates_a, sha_a = load(a_path)
    rates_b, sha_b = load(b_path)
    rng = np.random.default_rng(seed)
    fail_a = 1 - float(np.prod(1 - np.asarray(rates_a)))
    fail_b = 1 - float(np.prod(1 - np.asarray(rates_b)))
    out = {
        "files": {a_path: sha_a, b_path: sha_b},
        "sims": sims, "seed": seed, "max_mde_hr": x,
        "episode_failure_rate": {"A": fail_a, "B": fail_b},
        "naive_expected_fixed_share": {
            "A_prime_one_rerun": 1 - fail_a, "A_prime_within_three": 1 - fail_a ** 3,
            "B_one_rerun": 1 - fail_b, "B_within_three": 1 - fail_b ** 3,
        },
        "designs": [
            summarise("small A vs A'", rng, rates_a, rates_a, k, r_small, x, sims),
            summarise("small A vs B", rng, rates_a, rates_b, k, r_small, x, sims),
            summarise("large A vs A'", rng, rates_a, rates_a, k, r_large, x, sims),
            summarise("large A vs B", rng, rates_a, rates_b, k, r_large, x, sims),
        ],
    }
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
