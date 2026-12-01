"""A read-only view of one stored run as two halves, so a single run of an unchanged agent
can be read as an A and an A' by the launch study's naive rule and by Trace's compare,
through their own code, with no file of either tool changed and no byte of the store written.

A view is named NAME=BASE:LO:HI:R. It holds the rows of run BASE whose replicate index is in
LO..HI, restricted to the run's complete cells (a cell with exactly R rows, every one carrying
an outcome), with the replicate index rebased to 0..HI-LO. So for BASE with R = 44, the views
LO=0,HI=21 and LO=22,HI=43 pair replicate j with replicate j + 22 of the same task: the same
agent on the same task under a different seed, which is "the same input, run again".

A view named NAME=jsonl:PATH:LO:HI:R reads a per-episode JSON Lines file of the Tasks
calibration card (fields ``task_id``, ``attempt``, ``label``, ``arm_id``) as if it were a stored
run: the cell is the task id, the replicate index the attempt, the outcome the label, the config
``{"arm_id": ...}``; no trace. The same complete-cell and range rules apply.

The view answers ``runs``, ``manifest`` (the base manifest, run id renamed), ``tally`` (the
base run's tally, unchanged: it appears only in Trace's header block) and ``read``. It is
installed by replacing ``proofload.store.Store`` in this process before either tool imports
it; nothing on disk changes.

Usage:
  view.py --view NAME=BASE:LO:HI:R [--view ...] trace <poisson-trace arguments>
  view.py --view NAME=BASE:LO:HI:R [--view ...] naive <naive.py arguments>
  view.py --view NAME=BASE:LO:HI:R [--view ...] cells STORE NAME   (prints the view's cell count)
"""

from __future__ import annotations

import dataclasses
import importlib.util
import sys
from pathlib import Path

import poisson_prove.store as _ps

_BASE = _ps.Store
VIEWS: dict[str, tuple[str, int, int, int]] = {}

# The launch study's naive rule, naive.py beside this file.
NAIVE = Path(__file__).resolve().parent / "naive.py"


def parse(spec: str) -> tuple[str, tuple[str, int, int, int]]:
    name, rest = spec.split("=", 1)
    base, lo, hi, reps = rest.rsplit(":", 3)
    return name, (base, int(lo), int(hi), int(reps))


def _jsonl_frame(path: str):  # noqa: ANN202
    import json

    import pandas as pd

    rows = [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]
    return pd.DataFrame(
        {
            "config_hash": [str(r["task_id"]) for r in rows],
            "replicate_index": [int(r["attempt"]) for r in rows],
            "outcome": [r["label"] for r in rows],
            "config": [{"arm_id": r["arm_id"]} for r in rows],
            "error": [None] * len(rows),
            "trace": [None] * len(rows),
        }
    )


class ViewStore(_BASE):  # type: ignore[misc, valid-type]
    def runs(self) -> list[str]:
        held = super().runs()
        return sorted(
            held + [n for n, (b, *_r) in VIEWS.items() if b in held or b.startswith("jsonl:")]
        )

    def manifest(self, run_id: str):  # noqa: ANN201
        if run_id in VIEWS:
            return dataclasses.replace(super().manifest(VIEWS[run_id][0]), run_id=run_id)
        return super().manifest(run_id)

    def tally(self, run_id: str):  # noqa: ANN201
        return super().tally(VIEWS[run_id][0] if run_id in VIEWS else run_id)

    def read(self, run_id: str, **kw):  # noqa: ANN003, ANN201
        if run_id not in VIEWS:
            return super().read(run_id, **kw)
        base, lo, hi, reps = VIEWS[run_id]
        if base.startswith("jsonl:"):
            frame = _jsonl_frame(base[len("jsonl:"):])
        else:
            frame = super().read(base, **kw)
        has = frame["outcome"].notna()
        counts = frame[has].groupby("config_hash").size()
        rows = frame.groupby("config_hash").size()
        complete = set(counts[counts == reps].index) & set(rows[rows == reps].index)
        keep = frame["config_hash"].isin(complete) & frame["replicate_index"].between(lo, hi)
        out = frame[keep].copy()
        out["replicate_index"] = out["replicate_index"] - lo
        return out.reset_index(drop=True)


def main(argv: list[str]) -> int:
    while argv and argv[0] == "--view":
        name, spec = parse(argv[1])
        VIEWS[name] = spec
        argv = argv[2:]
    _ps.Store = ViewStore
    verb, rest = argv[0], argv[1:]
    if verb == "trace":
        from poisson_trace.cli import main as trace_main

        return trace_main(rest)
    if verb == "naive":
        spec = importlib.util.spec_from_file_location("naive", NAIVE)
        assert spec and spec.loader
        module = importlib.util.module_from_spec(spec)
        sys.argv = [str(NAIVE), *rest]
        spec.loader.exec_module(module)
        module.main()
        return 0
    if verb == "cells":
        frame = ViewStore(rest[0]).read(rest[1], meta=False, trace="none")
        print(rest[1], "rows", len(frame), "cells", frame["config_hash"].nunique())
        return 0
    raise SystemExit(f"unknown verb {verb}")


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
