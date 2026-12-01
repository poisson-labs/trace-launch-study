"""Per-task consistency and task-clustered intervals for one real set, as the real-data
pre-registration defines them (PREREGISTRATION-REAL-DATA.md). Reads the same rows the naive
rule and Trace read, through the same store view (view.py), and writes nothing but one JSON
object on stdout.

For a set of runs of one unchanged agent, pooled:
  n_c, f_c     episodes and failures (an outcome in --event) of cell c (a task, or a task at one
               temperature: Prove's config cell)
  p            pooled failure rate, sum f_c / sum n_c
  C            repeat-failure probability: given one failed episode of a cell, the chance that
               another episode of the same cell fails; sum f_c (f_c - 1) / sum f_c (n_c - 1)
  kappa        (C - p) / (1 - p): 0 when failures are pure chance at one rate (the synthetic
               agent), 1 when every cell either always fails or never does
The naive rule's two shares are recomputed here from the same pairing as naive.py and checked
equal to naive.py's own output, so the task-clustered interval is an interval on the number
naive.py printed. Intervals: percentile bootstrap over cells, 2,000 resamples, numpy seed 0.

Usage: consistency.py [--view NAME=BASE:LO:HI:R ...] --label TEXT --store STORE --a RUN
       --candidate RUN --event NAME [--event NAME ...] --naive-json PATH [--group-key KEY]
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import view  # noqa: E402

B = 2000
SEED = 0


def rows(store, run):  # noqa: ANN001, ANN201
    frame = store.read(run, meta=False, trace="none")
    out = {}
    for cell, rep, outcome, cfg in zip(
        frame["config_hash"], frame["replicate_index"], frame["outcome"], frame["config"]
    ):
        out[(str(cell), int(rep))] = (None if outcome is None else str(outcome), cfg)
    return out


def per_cell(a, c, events):  # noqa: ANN001, ANN201
    """Per cell: (n, f, failing inputs in A, fixed on one re-run, fixed within three)."""
    by_a: dict[str, list] = defaultdict(list)
    by_c: dict[str, dict] = defaultdict(dict)
    for (cell, rep), (o, _cfg) in a.items():
        by_a[cell].append((rep, o))
    for (cell, rep), (o, _cfg) in c.items():
        by_c[cell][rep] = o
    reps_c = 1 + max(rep for _cell, rep in c)
    out = {}
    for cell in set(by_a) | set(by_c):
        cand = by_c.get(cell, {})
        outs = [o for _r, o in by_a.get(cell, [])] + list(cand.values())
        fail = one = three = 0
        for rep, o in by_a.get(cell, []):
            if o not in events:
                continue
            fail += 1
            if rep in cand and cand[rep] not in events:
                one += 1
            if any(
                (rep + k) % reps_c in cand and cand[(rep + k) % reps_c] not in events
                for k in range(3)
            ):
                three += 1
        out[cell] = (len(outs), sum(1 for o in outs if o in events), fail, one, three)
    return out


def stats(tab, cells):  # noqa: ANN001, ANN201
    """Point values over the given cells (a list; repeats allowed, for the bootstrap)."""
    n_tot = f_tot = num = den = fail = one = three = 0
    for cell in cells:
        n, f, fa, on, th = tab[cell]
        n_tot += n
        f_tot += f
        num += f * (f - 1)
        den += f * (n - 1)
        fail += fa
        one += on
        three += th
    p = f_tot / n_tot if n_tot else float("nan")
    cc = num / den if den else float("nan")
    return {
        "episodes": n_tot,
        "failures": f_tot,
        "p": p,
        "C": cc,
        "kappa": (cc - p) / (1 - p) if den and p < 1 else float("nan"),
        "failing_inputs_in_a": fail,
        "fixed_on_one_rerun": one,
        "fixed_on_one_rerun_share": one / fail if fail else float("nan"),
        "fixed_within_three_reruns": three,
        "fixed_within_three_reruns_share": three / fail if fail else float("nan"),
    }


def profile(tab, cells):  # noqa: ANN001, ANN201
    counts = {cell: tab[cell][:2] for cell in cells}
    always = sum(1 for n, f in counts.values() if f == n)
    never = sum(1 for n, f in counts.values() if f == 0)
    fails_in_always = sum(f for n, f in counts.values() if f == n)
    total_f = sum(f for _n, f in counts.values())
    return {
        "cells": len(counts),
        "cells_always_fail": always,
        "cells_never_fail": never,
        "cells_mixed": len(counts) - always - never,
        "share_of_failures_in_always_failing_cells": fails_in_always / total_f if total_f else None,
    }


def boot(tab, cells):  # noqa: ANN001, ANN201
    rng = np.random.default_rng(SEED)
    keys = ("p", "C", "kappa", "fixed_on_one_rerun_share", "fixed_within_three_reruns_share")
    draws = {k: [] for k in keys}
    cells = sorted(cells)
    for _ in range(B):
        pick = [cells[i] for i in rng.integers(0, len(cells), len(cells))]
        s = stats(tab, pick)
        for k in keys:
            draws[k].append(s[k])
    out = {}
    for k in keys:
        v = np.array(draws[k], dtype=float)
        v = v[~np.isnan(v)]
        out[k] = [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] if len(v) else None
    return out


def block(tab, cells):  # noqa: ANN001, ANN201
    return {**stats(tab, cells), **profile(tab, cells), "task_clustered_95": boot(tab, cells)}


def main(argv: list[str]) -> int:
    while argv and argv[0] == "--view":
        name, spec = view.parse(argv[1])
        view.VIEWS[name] = spec
        argv = argv[2:]
    p = argparse.ArgumentParser()
    p.add_argument("--label", required=True)
    p.add_argument("--store", required=True)
    p.add_argument("--a", required=True)
    p.add_argument("--candidate", required=True)
    p.add_argument("--event", action="append", required=True)
    p.add_argument("--naive-json", required=True)
    p.add_argument("--group-key")
    ns = p.parse_args(argv)
    events = frozenset(ns.event)
    store = view.ViewStore(ns.store)
    a = rows(store, ns.a)
    c = rows(store, ns.candidate)
    cells = sorted({cell for cell, _r in a} | {cell for cell, _r in c})
    tab = per_cell(a, c, events)
    overall = block(tab, cells)
    naive = json.loads(Path(ns.naive_json).read_text())
    for k in ("failing_inputs_in_a", "fixed_on_one_rerun", "fixed_within_three_reruns"):
        if overall[k] != naive[k]:
            raise SystemExit(f"recomputed {k} {overall[k]} != naive.py's {naive[k]}")
    result = {
        "label": ns.label,
        "store": ns.store,
        "a": ns.a,
        "candidate": ns.candidate,
        "events": sorted(events),
        "bootstrap": {"resamples": B, "seed": SEED, "unit": "cell"},
        "naive_json_checked": ns.naive_json,
        "overall": overall,
    }
    if ns.group_key:
        groups: dict[str, set[str]] = defaultdict(set)
        for data in (a, c):
            for (cell, _rep), (_o, cfg) in data.items():
                groups[json.dumps(cfg.get(ns.group_key))].add(cell)
        result["group_key"] = ns.group_key
        result["groups"] = {g: block(tab, sorted(cs)) for g, cs in sorted(groups.items())}
    print(json.dumps(result, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
