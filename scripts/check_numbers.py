"""Check every real-data number the post "11% to 33%" prints against a rerun's output.

Reads the folder scripts/rerun.sh wrote (default: out) and prints one line per number: the
post's figure as printed, the rerun's value rounded the same way, and whether they agree.
Trace's detection limits are also recomputed with Schoenfeld's formula from the deaths the
rerun counted, because the post's limits were printed by a pre-release of Trace that used it;
see the README.

Exit status: 0 when every number agrees or differs only as the README lists (KNOWN_DIFFERENCES),
1 otherwise.

Usage: python scripts/check_numbers.py [OUT]
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from statistics import NormalDist

# Numbers that a released Trace prints differently from the post, each explained in the README.
KNOWN_DIFFERENCES = {
    "tau2 R.1 pair: Trace p",
    "tau2 R.1 pair: Trace detection limit",
    "tau2 T.4 arm A: Trace detection limit",
    "HumanEval: Trace detection limit",
}

SETS = (
    # key, name, post figures as printed (one re-run, within three, p, C, kappa, Trace)
    (
        "tau2-r1",
        "tau2 R.1 pair",
        {
            "one": "21 of 110 = 19.1% (11.5 – 28.0)",
            "three": "45 of 110 = 40.9% (26.7 – 55.9)",
            "pCk": "0.555 · 0.792 · 0.53",
            "trace": ("too small to tell", "0.522", "1.457"),
        },
    ),
    (
        "tau2-t4a",
        "tau2 T.4 arm A",
        {
            "one": "131 of 603 = 21.7% (14.7 – 30.6)",
            "three": "219 of 603 = 36.3% (26.0 – 48.8)",
            "pCk": "0.582 · 0.787 · 0.49",
            "trace": ("no significant difference", "0.879", "1.175"),
        },
    ),
    (
        "humaneval",
        "HumanEval",
        {
            "one": "153 of 1,338 = 11.4% (7.6 – 16.1)",
            "three": "373 of 1,338 = 27.9% (19.7 – 37.2)",
            "pCk": "0.130 · 0.808 · 0.78",
            "trace": ("no significant difference", "0.109", "1.113"),
        },
    ),
    (
        "calibration",
        "calibration card",
        {
            "one": "158 of 479 = 33.0% (28.5 – 38.1)",
            "three": "214 of 479 = 44.7% (39.3 – 50.5)",
            "pCk": "0.327 · 0.664 · 0.50",
            "trace": None,
        },
    ),
)

# HumanEval by temperature: "at 0.0, 8.8% ... (κ 0.89); at 0.7, 14.2% (κ 0.67)".
BY_TEMPERATURE = {"0.0": ("8.8%", "0.89"), "0.7": ("14.2%", "0.67")}


def pct(x: float) -> str:
    return f"{100 * x:.1f}"


def count(n: int) -> str:
    return f"{n:,}"


def share_line(n: int, of: int, share: float, ci: list[float]) -> str:
    return f"{count(n)} of {count(of)} = {pct(share)}% ({pct(ci[0])} – {pct(ci[1])})"


def schoenfeld(deaths: int, alpha: float = 0.05, power: float = 0.8) -> float:
    z = NormalDist().inv_cdf
    return math.exp((z(1 - alpha / 2) + z(power)) / math.sqrt(deaths * 0.25))


def main(argv: list[str]) -> int:
    out = Path(argv[0] if argv else "out")
    rows: list[tuple[str, str, str]] = []

    def check(label: str, post: str, rerun: str) -> None:
        rows.append((label, post, rerun))

    for key, name, post in SETS:
        c = json.loads((out / key / "consistency.json").read_text())["overall"]
        n = json.loads((out / key / "naive.json").read_text())
        ci = c["task_clustered_95"]
        check(
            f"{name}: fixed on one re-run",
            post["one"],
            share_line(
                n["fixed_on_one_rerun"],
                n["failing_inputs_in_a"],
                n["fixed_on_one_rerun_share"],
                ci["fixed_on_one_rerun_share"],
            ),
        )
        check(
            f"{name}: fixed within three re-runs",
            post["three"],
            share_line(
                n["fixed_within_three_reruns"],
                n["failing_inputs_in_a"],
                n["fixed_within_three_reruns_share"],
                ci["fixed_within_three_reruns_share"],
            ),
        )
        check(
            f"{name}: p · C · κ",
            post["pCk"],
            f"{c['p']:.3f} · {c['C']:.3f} · {c['kappa']:.2f}",
        )
        if post["trace"] is None:
            continue
        cmp = json.loads((out / key / "compare.json").read_text())
        verdict, p, limit = post["trace"]
        comp = cmp["comparison"]
        deaths = cmp["runs"]["a"]["placement"]["died"] + cmp["runs"]["b"]["placement"]["died"]
        check(f"{name}: Trace verdict", verdict, cmp["verdict"])
        check(f"{name}: Trace p", p, f"{comp['p']:.3f}")
        check(
            f"{name}: Trace detection limit",
            limit,
            f"{comp['mde_hazard_ratio']:.3f}",
        )
        check(
            f"{name}: Schoenfeld limit from {deaths:,} deaths",
            limit,
            f"{schoenfeld(deaths):.3f}",
        )

    groups = json.loads((out / "humaneval" / "consistency.json").read_text())["groups"]
    for temp, (share, kappa) in BY_TEMPERATURE.items():
        g = groups[temp]
        check(f"HumanEval at temperature {temp}: one re-run", share, f"{pct(g['fixed_on_one_rerun_share'])}%")
        check(f"HumanEval at temperature {temp}: κ", kappa, f"{g['kappa']:.2f}")

    # The summary figures and the pre-registered readings, over the four sets.
    overall = {
        key: json.loads((out / key / "consistency.json").read_text())["overall"] for key, _n, _p in SETS
    }
    ones = [o["fixed_on_one_rerun_share"] for o in overall.values()]
    threes = [o["fixed_within_three_reruns_share"] for o in overall.values()]
    check("range, fixed on one re-run", "11% to 33%", f"{100 * min(ones):.0f}% to {100 * max(ones):.0f}%")
    check(
        "range, fixed within three re-runs",
        "28% to 45%",
        f"{100 * min(threes):.0f}% to {100 * max(threes):.0f}%",
    )
    cs = [o["C"] for o in overall.values()]
    ps = [o["p"] for o in overall.values()]
    check("range of C", "0.66 to 0.81", f"{min(cs):.2f} to {max(cs):.2f}")
    check("range of p", "0.13 to 0.58", f"{min(ps):.2f} to {max(ps):.2f}")
    ci_one = {k: o["task_clustered_95"]["fixed_on_one_rerun_share"] for k, o in overall.items()}
    ci_three = {k: o["task_clustered_95"]["fixed_within_three_reruns_share"] for k, o in overall.items()}
    check(
        "one re-run: sets whose interval lies below 0.5",
        "all four",
        "all four" if all(hi < 0.5 for _lo, hi in ci_one.values()) else "not all four",
    )
    above = sorted(k for k, (lo, _hi) in ci_one.items() if lo > 0.10)
    contains = sorted(k for k, (lo, hi) in ci_one.items() if lo <= 0.10 <= hi)
    check(
        "one re-run: interval above 0.10 / containing 0.10",
        "three sets / HumanEval",
        f"{'three sets' if len(above) == 3 else f'{len(above)} sets'} / {', '.join(contains) or 'none'}".replace(
            "humaneval", "HumanEval"
        ),
    )
    check(
        "within three: lowest lower bound, all above 0.10",
        "19.7%, yes",
        f"{pct(min(lo for lo, _hi in ci_three.values()))}%, "
        + ("yes" if all(lo > 0.10 for lo, _hi in ci_three.values()) else "no"),
    )

    unexpected = 0
    width = max(len(r[0]) for r in rows)
    for label, post, rerun in rows:
        same = post == rerun
        mark = (
            "same"
            if same
            else ("differs, as the README explains" if label in KNOWN_DIFFERENCES else "DIFFERS")
        )
        if not same and label not in KNOWN_DIFFERENCES:
            unexpected += 1
        if same and label in KNOWN_DIFFERENCES:
            mark = "same (listed as a difference in the README)"
            unexpected += 1
        print(f"{label:<{width}}  post: {post:<34}  rerun: {rerun:<34}  {mark}")
    print(f"\n{len(rows)} numbers checked; {unexpected} unexpected")
    return 1 if unexpected else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
