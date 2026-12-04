"""Check every synthetic figure the post "11% to 33%" prints against a rerun's output.

Reads the folder scripts/synthetic.sh wrote (default: out) and prints one line per figure: the
post's figure as printed, the rerun's value rounded the same way, and whether they agree. Then
a table of every detection limit: the post's, the released Trace's, and Schoenfeld's formula on
the deaths the rerun counted, because the post's limits were printed by a pre-release of Trace
that used that formula; see the README.

Exit status: 0 when every figure agrees or differs only as the README lists (the detection
limits), 1 otherwise.

Usage: python scripts/check_synthetic.py [OUT]
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
import tomllib
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parents[1]

# The digest of the sealed file, as the pre-registration states it (PREREGISTRATION.md).
SEALED_SHA256 = "a83ebe9cd0c3fa6b7c7e5c7e22d2dc660c93b1b72ac0e33278f093b84fb4d691"

# The re-run rule's table, as the post prints it: failing inputs, one re-run, within three.
NAIVE = {
    "large-A-vs-A2": ("large A vs A'", "532", "390 = 73.3%", "523 = 98.3%"),
    "large-A-vs-B": ("large A vs B", "532", "351 = 66.0%", "511 = 96.1%"),
    "small-A-vs-A2": ("small A vs A'", "28", "23 = 82%", "28 = 100%"),
    "small-A-vs-B": ("small A vs B", "28", "12 = 43%", "20 = 71%"),
}

# Trace on each pair, as the post prints it: verdict, p.
TRACE = {
    "large-A-vs-A2": ("no significant difference", "0.597"),
    "large-A-vs-B": ("different", "1.65e-09"),
    "small-A-vs-A2": ("too small to tell", "0.397"),
    "small-A-vs-B": ("different", "9.52e-04"),
}

# Every detection limit the post prints for the synthetic half (hazard ratio).
LIMITS = {
    "large A vs A'": "1.188",
    "large A vs B": "1.174",
    "small A vs A'": "2.245",
    "large A vs B, step review": "1.251",
    "large A vs B, step sample": "1.357",
    "large A vs B, step measure": "1.416",
    "200 null pairs, lowest": "1.180",
    "200 null pairs, highest": "1.192",
}


def pct(x: float, places: int = 1) -> str:
    return f"{100 * x:.{places}f}"


def schoenfeld(deaths: int, alpha: float = 0.05, power: float = 0.8) -> float:
    z = NormalDist().inv_cdf
    return math.exp((z(1 - alpha / 2) + z(power)) / math.sqrt(deaths * 0.25))


def main(argv: list[str]) -> int:
    out = Path(argv[0] if argv else "out") / "synthetic"
    rows: list[tuple[str, str, str]] = []

    def check(label: str, post: str, rerun: str) -> None:
        rows.append((label, post, rerun))

    def load(rel: str) -> dict:
        return json.loads((out / rel).read_text())

    # The design: every stage fails at 0.10, so 1 - 0.9^3 of episodes fail.
    rates = tomllib.loads((ROOT / "study/trace_launch_study/rates_a.toml").read_text())["stages"]
    alive = math.prod(1 - r for r in rates.values())
    check("A: share of episodes that fail, by design", "27.1%", f"{pct(1 - alive)}%")

    # The re-run rule on the four pairs.
    for key, (name, n_post, one_post, three_post) in NAIVE.items():
        n = load(f"naive/{key}.json")
        places = 1 if key.startswith("large") else 0
        check(f"{name}: failing inputs in A", n_post, str(n["failing_inputs_in_a"]))
        check(
            f"{name}: fixed on one re-run",
            one_post,
            f"{n['fixed_on_one_rerun']} = {pct(n['fixed_on_one_rerun_share'], places)}%",
        )
        check(
            f"{name}: fixed within three re-runs",
            three_post,
            f"{n['fixed_within_three_reruns']} = {pct(n['fixed_within_three_reruns_share'], places)}%",
        )

    # The synthetic control row of the post's main table.
    c = load("consistency.json")["overall"]
    ci = load("consistency.json")["overall"]["task_clustered_95"]["fixed_on_one_rerun_share"]
    check(
        "synthetic row: fixed on one re-run",
        "390 of 532 = 73.3% (69.8 – 76.9)",
        f"{c['fixed_on_one_rerun']} of {c['failing_inputs_in_a']} = "
        f"{pct(c['fixed_on_one_rerun_share'])}% ({pct(ci[0])} – {pct(ci[1])})",
    )
    check(
        "synthetic row: within three",
        "523 of 532 = 98.3%",
        f"{c['fixed_within_three_reruns']} of {c['failing_inputs_in_a']} = "
        f"{pct(c['fixed_within_three_reruns_share'])}%",
    )
    check(
        "synthetic row: p · C · κ", "0.264 · 0.267 · 0.005", f"{c['p']:.3f} · {c['C']:.3f} · {c['kappa']:.3f}"
    )

    # Trace on the four pairs.
    for key, (verdict, p) in TRACE.items():
        r = load(f"compare/{key}.json")
        name = NAIVE[key][0]
        check(f"{name}: Trace verdict", verdict, r["verdict"])
        rerun_p = r["comparison"]["p"]
        check(f"{name}: Trace p", p, f"{rerun_p:.2e}" if "e" in p else f"{rerun_p:.3f}")

    # The planted change: deaths by step, the per-step q, and the sealed stage.
    planted = load("compare/large-A-vs-B.json")
    per = {r["cause"]: r for r in planted["per_cause"]}
    for step, (a, b) in {
        "review": ("206", "422"),
        "sample": ("180", "157"),
        "measure": ("146", "114"),
    }.items():
        check(
            f"large A vs B: deaths at step {step}, A · B",
            f"{a} · {b}",
            f"{per[step]['deaths_a']} · {per[step]['deaths_b']}",
        )
    for step, q in {"review": "1.67e-20", "measure": "0.422", "sample": "0.865"}.items():
        v = per[step]["q"]
        check(f"large A vs B: step {step}, q", q, f"{v:.2e}" if "e" in q else f"{v:.3f}")
    sealed = ROOT / "study/trace_launch_study/sealed_b.toml"
    digest = hashlib.sha256(sealed.read_bytes()).hexdigest()
    check("sealed file: sha256 as pre-registered", "yes", "yes" if digest == SEALED_SHA256 else "no")
    b_rates = tomllib.loads(sealed.read_text())["stages"]
    changed = [s for s in rates if rates[s] != b_rates[s]]
    below = sorted(s for s, r in per.items() if r["q"] < 0.05)
    check("sealed stage", "review", ", ".join(changed))
    check("large A vs B: steps under q = 0.05", "review", ", ".join(below))

    # The 200 null pairs.
    s = load("null-pairs-summary.json")
    lo, hi = s["wilson95"]
    check(
        "null pairs: called different",
        "11 of 200 = 5.5% (3.1% to 9.6%)",
        f"{s['called_different']} of {s['pairs']} = {pct(s['rate'])}% ({pct(lo)}% to {pct(hi)}%)",
    )
    check("null pairs: interval contains 0.05", "yes", "yes" if s["interval_contains_0_05"] else "no")
    check("null pairs: no significant difference", "189", str(s["no_significant_difference"]))
    check("null pairs: too small to tell", "0", str(s["too_small_to_tell"]))
    check(
        "null pairs: p-values in twenty bins",
        "11, 8, 4, 18, 9, 12, 6, 13, 10, 10, 7, 16, 9, 2, 5, 6, 15, 15, 6, 18",
        ", ".join(str(b) for b in s["p_histogram_20_bins"]),
    )
    check(
        "null pairs: some step's q below 0.05",
        "12 of 200 = 6.0%",
        f"{s['per_step_any_q_below_0_05']} of {s['pairs']} = {pct(s['per_step_any_q_below_0_05'] / s['pairs'])}%",
    )

    unexpected = 0
    width = max(len(r[0]) for r in rows)
    for label, post, rerun in rows:
        same = post == rerun
        if not same:
            unexpected += 1
        print(f"{label:<{width}}  post: {post:<36}  rerun: {rerun:<36}  {'same' if same else 'DIFFERS'}")

    # The detection limits: the post's, the released Trace's, and Schoenfeld's on the deaths.
    pairs = rows_of_limits(out)
    print("\nDetection limits (hazard ratio): post · released Trace · Schoenfeld on the rerun's deaths")
    width = max(len(k) for k in LIMITS)
    for label, post in LIMITS.items():
        released, deaths = pairs[label]
        school = schoenfeld(deaths)
        agrees = f"{school:.3f}" == post
        if not agrees:
            unexpected += 1
        print(
            f"{label:<{width}}  post: {post}  released: {released:.3f}  "
            f"Schoenfeld from {deaths:,} deaths: {school:.3f}  "
            f"{'the post is Schoenfeld' if agrees else 'DIFFERS'}"
        )

    print(f"\n{len(rows) + len(LIMITS)} figures checked; {unexpected} unexpected")
    return 1 if unexpected else 0


def rows_of_limits(out: Path) -> dict[str, tuple[float, int]]:
    """Each limit the post prints: the released Trace's value and the deaths it rests on."""
    got: dict[str, tuple[float, int]] = {}
    for key, name in (
        ("large-A-vs-A2", "large A vs A'"),
        ("large-A-vs-B", "large A vs B"),
        ("small-A-vs-A2", "small A vs A'"),
    ):
        r = json.loads((out / "compare" / f"{key}.json").read_text())
        deaths = r["runs"]["a"]["placement"]["died"] + r["runs"]["b"]["placement"]["died"]
        got[name] = (r["comparison"]["mde_hazard_ratio"], deaths)
    planted = json.loads((out / "compare" / "large-A-vs-B.json").read_text())
    for r in planted["per_cause"]:
        got[f"large A vs B, step {r['cause']}"] = (r["mde_hazard_ratio"], r["deaths_a"] + r["deaths_b"])
    nulls = [json.loads(line) for line in (out / "null-pairs.jsonl").read_text().splitlines() if line]
    low = min(nulls, key=lambda r: r["mde_hazard_ratio"])
    high = max(nulls, key=lambda r: r["mde_hazard_ratio"])
    # Schoenfeld's limit falls as deaths rise, so the pre-release's lowest limit is the pair
    # with the most deaths, and its highest the pair with the fewest.
    most = max(nulls, key=lambda r: r["died_a"] + r["died_b"])
    fewest = min(nulls, key=lambda r: r["died_a"] + r["died_b"])
    got["200 null pairs, lowest"] = (low["mde_hazard_ratio"], most["died_a"] + most["died_b"])
    got["200 null pairs, highest"] = (high["mde_hazard_ratio"], fewest["died_a"] + fewest["died_b"])
    return got


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
