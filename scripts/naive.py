"""The naive method, as the pre-registration defines it: take the baseline run's failing
inputs and re-run exactly those inputs on the candidate run, then count how many "pass".

An input is a (cell, replicate index) pair: the cell is the task, and the candidate run holds
one fresh episode of that task at the same replicate index (a fresh salt, so fresh agent
draws). "Fixed on one re-run": the candidate's row for that input is not a death. "Fixed
within three re-runs": any of the candidate's rows at replicate indices j, j+1, j+2 (mod R)
in that cell is not a death, the way an engine that keeps testing until the failure stops
would count it. Shares carry Wilson 95% intervals.

Usage: naive.py STORE A CANDIDATE --event NAME [--event NAME ...] [--label TEXT]
Prints one JSON object.
"""

from __future__ import annotations

import argparse
import json
import math

from poisson_prove.store import Store


def wilson(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (centre - half, centre + half)


def rows_of(store: Store, run_id: str) -> dict[tuple[str, int], str | None]:
    frame = store.read(run_id, meta=False, trace="none")
    out: dict[tuple[str, int], str | None] = {}
    for cell, rep, outcome in zip(frame["config_hash"], frame["replicate_index"], frame["outcome"]):
        out[(str(cell), int(rep))] = None if outcome is None else str(outcome)
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("store")
    p.add_argument("a")
    p.add_argument("candidate")
    p.add_argument("--event", action="append", required=True)
    p.add_argument("--label", default="")
    ns = p.parse_args()
    events = frozenset(ns.event)
    store = Store(ns.store)
    a = rows_of(store, ns.a)
    c = rows_of(store, ns.candidate)
    reps = 1 + max(rep for _cell, rep in c)
    failing = sorted(key for key, outcome in a.items() if outcome in events)
    missing = [key for key in failing if key not in c]
    if missing:
        raise SystemExit(f"{len(missing)} failing inputs of {ns.a} have no row in {ns.candidate}")
    one = sum(1 for key in failing if c[key] not in events)
    three = 0
    for cell, rep in failing:
        if any(c.get((cell, (rep + k) % reps)) not in events for k in range(3)):
            three += 1
    n = len(failing)
    deaths_c = sum(1 for outcome in c.values() if outcome in events)
    result = {
        "label": ns.label,
        "store": ns.store,
        "a": ns.a,
        "candidate": ns.candidate,
        "events": sorted(events),
        "rows_a": len(a),
        "rows_candidate": len(c),
        "replicates": reps,
        "failing_inputs_in_a": n,
        "deaths_in_candidate": deaths_c,
        "fixed_on_one_rerun": one,
        "fixed_on_one_rerun_share": one / n if n else None,
        "fixed_on_one_rerun_wilson95": list(wilson(one, n)) if n else None,
        "fixed_within_three_reruns": three,
        "fixed_within_three_reruns_share": three / n if n else None,
        "fixed_within_three_reruns_wilson95": list(wilson(three, n)) if n else None,
    }
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
