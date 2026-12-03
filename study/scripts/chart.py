"""The Trace Launch Study's chart, from the tool's own output: survival curves with Greenwood
bands per arm at each size (from `where --json`), Trace's verdict lines (from `compare --json`),
the naive method's "fixed" shares (from naive.py), the false-alarm count (from the pairs
file) and the real tau2 null pair. Stdlib only; the PNG is rendered by rsvg-convert. Every
word on the image is a run id, a count, a step name, p, a detection limit, a rate or a verdict
line Trace printed.

Usage: chart.py EVIDENCE_DIR OUT_STEM   (writes OUT_STEM.svg and OUT_STEM.png)
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

EV = Path(sys.argv[1])
OUT = Path(sys.argv[2])

INK, INK2, GRID, SURF, RULE = "#0b0b0b", "#52514e", "#e5e4e0", "#fcfcfb", "#c9c8c3"
COL = {"A": "#2a78d6", "A2": "#1baf7a", "B": "#eb6834"}
BAND = {"A": "#c8dcf5", "A2": "#c2ecdc", "B": "#f9d3c3"}
LABEL = {"A": "A", "A2": "A′ (nothing changed)", "B": "B (planted change)"}
FONT = "font-family=\"Helvetica, Arial, sans-serif\""


def load(name):
    return json.loads((EV / name).read_text())


def wilson(k, n, z=1.959964):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, fill=INK, size=12, anchor="start", weight="normal"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" fill="{fill}" font-size="{size}" '
            f'text-anchor="{anchor}" font-weight="{weight}">{esc(s)}</text>')


def steps(rows, key, last, start=1.0):
    pts = [(0.0, start)]
    level = start
    for r in rows:
        pts.append((r["step"], level))
        pts.append((r["step"], r[key]))
        level = r[key]
    pts.append((last, level))
    return pts


class Panel:
    def __init__(self, x, y, w, h, last):
        self.x, self.y, self.w, self.h, self.last = x, y, w, h, last

    def sx(self, v):
        return self.x + self.w * v / self.last

    def sy(self, v):
        return self.y + self.h * (1 - v)

    def fmt(self, pts):
        return " ".join(f"{self.sx(a):.1f},{self.sy(b):.1f}" for a, b in pts)

    def axes(self, xticks):
        out = []
        for t in (0, 0.25, 0.5, 0.75, 1):
            out.append(f'<line x1="{self.x}" y1="{self.sy(t):.1f}" x2="{self.x + self.w}" '
                       f'y2="{self.sy(t):.1f}" stroke="{GRID}"/>')
            out.append(text(self.x - 6, self.sy(t) + 4, f"{t:g}", INK2, 11, "end"))
        for t in xticks:
            out.append(f'<line x1="{self.sx(t):.1f}" y1="{self.y + self.h}" x2="{self.sx(t):.1f}" '
                       f'y2="{self.y + self.h + 4}" stroke="{INK2}"/>')
            out.append(text(self.sx(t), self.y + self.h + 16, str(t), INK2, 11, "middle"))
        out.append(f'<line x1="{self.x}" y1="{self.y + self.h}" x2="{self.x + self.w}" '
                   f'y2="{self.y + self.h}" stroke="{INK2}"/>')
        out.append(text(self.x + self.w, self.y + self.h + 30, "step", INK2, 11, "end"))
        out.append(f'<text transform="translate({self.x - 34} {self.y + self.h / 2:.1f}) rotate(-90)" '
                   f'fill="{INK2}" font-size="11" text-anchor="middle">share of runs still going</text>')
        return out

    def curve(self, where, arm):
        rows = where["curve"]
        up, lo = steps(rows, "hi", self.last), steps(rows, "lo", self.last)
        band = f'<polygon points="{self.fmt(up)} {self.fmt(lo[::-1])}" fill="{BAND[arm]}" opacity="0.6"/>'
        line = (f'<polyline points="{self.fmt(steps(rows, "survival", self.last))}" fill="none" '
                f'stroke="{COL[arm]}" stroke-width="2" stroke-linejoin="round"/>')
        return band, line


W, H = 1240, 1200
parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'{FONT} font-size="12">', f'<rect width="{W}" height="{H}" fill="{SURF}"/>']

ids = dict(line.split() for line in (EV / "runs" / "run-ids.txt").read_text().splitlines())
where = {k: load(f"compare/where-{k}.json") for k in ids}
cmp = {k: load(f"compare/{k}.json") for k in ("small-A-vs-A2", "small-A-vs-B", "large-A-vs-A2", "large-A-vs-B")}
naive = {k: load(f"naive/{k}.json") for k in ("small-A-vs-A2", "small-A-vs-B", "large-A-vs-A2", "large-A-vs-B")}
target = where["small-A"]["run"]["target_id"]

parts.append(text(40, 30, f"{target} · event: wrong_state · clock: leaf span index, by step name", INK, 15, weight="600"))
parts.append(text(40, 50, "Kaplan–Meier over leaf-span index; band: Greenwood, plain, 95%. "
             "Comparison: log-rank, stratified by config cell (50 tasks), unpaired; α = 0.05; --max-mde-hr 1.3.", INK2, 12))

# --- the two size panels ---
for col, size in enumerate(("small", "large")):
    px = 90 + col * 600
    p = Panel(px, 96, 470, 250, 3)
    reps = 2 if size == "small" else 40
    parts.append(text(px, 84, f"{size}: 50 tasks × {reps} replicates = {reps * 50} runs per arm", INK, 13, weight="600"))
    parts += p.axes((0, 1, 2, 3))
    for arm in ("A", "A2", "B"):
        band, _ = p.curve(where[f"{size}-{arm}"], arm)
        parts.append(band)
    for arm in ("A", "A2", "B"):
        _, line = p.curve(where[f"{size}-{arm}"], arm)
        parts.append(line)
    # legend with counts
    ly = p.y + p.h + 48
    for arm in ("A", "A2", "B"):
        w = where[f"{size}-{arm}"]
        pl = w["run"]["placement"]
        deaths = ", ".join(f"{c['cause']} {c['deaths']}" for c in w["causes"])
        parts.append(f'<rect x="{px}" y="{ly - 9}" width="10" height="10" rx="2" fill="{COL[arm]}"/>')
        parts.append(text(px + 16, ly, f"{LABEL[arm]}  {w['run']['run_id']} · placed {pl['placed']} · died {pl['died']} · ended {pl['ended']}", INK, 11))
        parts.append(text(px + 16, ly + 14, f"deaths by step: {deaths}", INK2, 11))
        ly += 30
    # the two verdicts
    ly += 6
    for pair, label in ((f"{size}-A-vs-A2", "A vs A′"), (f"{size}-A-vs-B", "A vs B")):
        c = cmp[pair]["comparison"]
        p_text = f"{c['p']:.3f}" if c["p"] >= 0.001 else f"{c['p']:.2e}"
        parts.append(text(px, ly, f"{label}: χ² = {c['statistic']:.3f}, p = {p_text}; could not have detected a hazard ratio below {c['mde_hazard_ratio']:.3f}", INK2, 11))
        ly += 15
        verdict = c["verdict"]
        if verdict == "different":
            direction = "earlier in B" if "earlier in B" in c["direction"] else "later in B"
            line = f"different: runs die {direction} (log-rank, stratified by cell, p = {p_text})"
        elif verdict == "no significant difference":
            line = f"no significant difference (p = {p_text}); could not have detected a hazard ratio below {c['mde_hazard_ratio']:.3f}"
        else:
            line = f"too small to tell: could not have detected a hazard ratio below {c['mde_hazard_ratio']:.3f}, and {c['max_mde_hr']:g} was asked for"
        parts.append(text(px, ly, line, INK, 12, weight="600"))
        ly += 20
    # per-step q for A vs B
    per = cmp[f"{size}-A-vs-B"]["per_cause"]
    q = " · ".join(f"{r['cause']} q = {r['q']:.2e}" if r['q'] < 0.001 else f"{r['cause']} q = {r['q']:.3f}" for r in per)
    parts.append(text(px, ly, "A vs B per step (cause-specific log-rank, stratified by cell, Benjamini–Hochberg at q = 0.05):", INK2, 11))
    parts.append(text(px, ly + 15, q, INK2, 11))

# --- the naive method panel ---
ny = 650
parts.append(f'<line x1="40" y1="{ny - 24}" x2="{W - 40}" y2="{ny - 24}" stroke="{RULE}"/>')
parts.append(text(40, ny, "Re-run validation on the same stored runs: A's failing inputs re-run on the candidate, share that came back not failing (Wilson 95%)", INK, 13, weight="600"))
bx, by, bw = 90, ny + 24, 380
labels = (("small-A-vs-A2", "small, A′"), ("small-A-vs-B", "small, B"), ("large-A-vs-A2", "large, A′"), ("large-A-vs-B", "large, B"))
row_h = 34
for i, (k, lab) in enumerate(labels):
    n = naive[k]
    y = by + i * row_h
    share = n["fixed_on_one_rerun_share"]
    lo, hi = n["fixed_on_one_rerun_wilson95"]
    three = n["fixed_within_three_reruns_share"]
    parts.append(text(bx, y + 12, lab, INK, 11, "end"))
    parts.append(f'<rect x="{bx + 10}" y="{y}" width="{bw}" height="16" fill="{GRID}"/>')
    parts.append(f'<rect x="{bx + 10}" y="{y}" width="{bw * share:.1f}" height="16" rx="3" fill="{COL["A2"] if "A2" in k else COL["B"]}"/>')
    parts.append(f'<line x1="{bx + 10 + bw * lo:.1f}" y1="{y + 8}" x2="{bx + 10 + bw * hi:.1f}" y2="{y + 8}" stroke="{INK}" stroke-width="1.5"/>')
    parts.append(text(bx + 10 + bw + 8, y + 12, f"{n['fixed_on_one_rerun']} of {n['failing_inputs_in_a']} \"fixed\" on one re-run = {share * 100:.0f}% [{lo * 100:.0f}, {hi * 100:.0f}]; within three re-runs {three * 100:.0f}%", INK, 11))
    c = cmp[k]["comparison"]
    parts.append(text(bx + 10 + bw + 8, y + 26, f"Trace on the same pair: {c['verdict']}", INK2, 11))
for t in (0, 0.5, 1):
    parts.append(text(bx + 10 + bw * t, by + 4 * row_h + 8, f"{t * 100:.0f}%", INK2, 10, "middle"))

# --- false alarms ---
fy = by + 4 * row_h + 40
pairs_file = EV / "false-alarm-pairs.jsonl"
rows = [json.loads(l) for l in pairs_file.read_text().splitlines() if l.strip()] if pairs_file.exists() else []
if rows:
    k = sum(1 for r in rows if r["verdict"] == "different")
    n = len(rows)
    lo, hi = wilson(k, n)
    tst = sum(1 for r in rows if r["verdict"] == "too small to tell")
    mdes = [r["mde_hazard_ratio"] for r in rows]
    parts.append(text(40, fy, f"False-alarm check: {n} independent A vs A′ pairs at 2000 runs per arm, nothing changed", INK, 13, weight="600"))
    parts.append(text(40, fy + 20, f"called different: {k} of {n} = {k / n * 100:.1f}% (Wilson 95% {lo * 100:.1f} – {hi * 100:.1f}); nominal 5%; too small to tell: {tst}; detection limit {min(mdes):.3f} – {max(mdes):.3f}", INK, 12))
    # p histogram, 20 bins
    hx, hy, hw, hh = 90, fy + 40, 470, 70
    bins = [0] * 20
    for r in rows:
        bins[min(19, int(r["p"] * 20))] += 1
    top = max(bins) or 1
    for i, b in enumerate(bins):
        x0 = hx + hw * i / 20
        parts.append(f'<rect x="{x0 + 1:.1f}" y="{hy + hh - hh * b / top:.1f}" width="{hw / 20 - 2:.1f}" height="{hh * b / top:.1f}" fill="{COL["A"] if i == 0 else GRID}"/>')
    parts.append(f'<line x1="{hx}" y1="{hy + hh}" x2="{hx + hw}" y2="{hy + hh}" stroke="{INK2}"/>')
    for t in (0, 0.05, 0.5, 1):
        parts.append(text(hx + hw * t, hy + hh + 14, f"{t:g}", INK2, 10, "middle"))
    parts.append(text(hx + hw, hy + hh + 28, "p, 20 bins; the first bin is p < 0.05", INK2, 10, "end"))

# --- the real tau2 pair ---
tx = 690
ta = load("tau2/where-20260915T210140Z-4847.json")
tb = load("tau2/where-20260915T211148Z-965d.json")
tc = load("tau2/compare-1.3.json")
p = Panel(tx + 50, fy + 40, 440, 150, 44)
parts.append(text(tx, fy, f"Real null pair: {ta['run']['target_id']} · event: unsolved", INK, 13, weight="600"))
parts.append(text(tx, fy + 20, "two stored runs of one agent, 50 tasks × 4 replicates, same seeds, nothing changed", INK2, 12))
parts += p.axes((0, 10, 20, 30, 40))
for arm, w in (("A", ta), ("B", tb)):
    band, _ = p.curve(w, arm)
    parts.append(band)
for arm, w in (("A", ta), ("B", tb)):
    _, line = p.curve(w, arm)
    parts.append(line)
ly = p.y + p.h + 46
for arm, w in (("A", ta), ("B", tb)):
    pl = w["run"]["placement"]
    parts.append(f'<rect x="{tx}" y="{ly - 9}" width="10" height="10" rx="2" fill="{COL[arm]}"/>')
    parts.append(text(tx + 16, ly, f"{w['run']['run_id']} · placed {pl['placed']} · died {pl['died']} · ended {pl['ended']} · median step {w['median_step']}", INK, 11))
    ly += 16
c = tc["comparison"]
parts.append(text(tx, ly + 4, f"log-rank over {c['cells']} common cells: χ² = {c['statistic']:.3f}, p = {c['p']:.3f}; could not have detected a hazard ratio below {c['mde_hazard_ratio']:.3f}", INK2, 11))
parts.append(text(tx, ly + 22, f"too small to tell: could not have detected a hazard ratio below {c['mde_hazard_ratio']:.3f}, and {c['max_mde_hr']:g} was asked for", INK, 12, weight="600"))

parts.append(text(40, H - 14, f"Poisson Trace 0.1.0 · Prove {ta['prove']['version']} · synthetic arms on Poisson Tasks' scripted depth:d3 chain, planted by construction · the tau2 pair is real and its steps are model calls", INK2, 11))
parts.append("</svg>")
svg = OUT.with_suffix(".svg")
svg.write_text("\n".join(parts) + "\n")
subprocess.run(["rsvg-convert", "-z", "2", "-o", str(OUT.with_suffix(".png")), str(svg)], check=True)
print("wrote", svg, OUT.with_suffix(".png"), "false-alarm pairs read:", len(rows))
