# Trace launch study: the real-data runs

The stored runs, the analysis scripts and the pre-registrations behind the real-data numbers
of the post **[11% to 33%](https://poissonlabs.ai/research/trace-launch-study/)**.

The post asks how often re-running a failing input on an agent that nobody changed brings it
back "fixed". On four real agents the answer was **11% to 33%** on one re-run and **28% to 45%**
within three. This repository lets anyone recompute those numbers, and Poisson Trace's
comparison on the same runs, from the stored runs with released packages from PyPI.

## What was measured

Every stored set of real agent runs where the same agent, unchanged, ran the same inputs more
than once, and which passed a rule written before any of them was read
([`PREREGISTRATION-REAL-DATA.md`](PREREGISTRATION-REAL-DATA.md), section 3):

| Set | Agent and model | Inputs × repeats | Pairing | Where the runs are |
|---|---|---|---|---|
| τ²-bench airline, R.1 pair | τ²-bench's airline agent and simulated user, gpt-4.1-mini-2025-04-14, temperature 0 | 50 tasks × 4, two runs ten minutes apart (2026-09-15) | the same task, replicate and seed in each run | [poisson-labs/same-run-twice](https://github.com/poisson-labs/same-run-twice) at `f50f7a0`, fetched and checked by `scripts/fetch_public.py` |
| τ²-bench airline, T.4 arm A | the same agent, unpatched | 47 tasks × 44 in one run (2026-09-17) | replicates 0–21 against 22–43 of the same task, fresh seeds | [`runs/20260917T142935Z-10b3`](runs/20260917T142935Z-10b3) |
| HumanEval, golden pilot | a thin run-tests-then-submit loop on gpt-4o-mini-2024-07-18, temperatures 0.0 and 0.7 | 164 problems × 2 temperatures × 32, two runs 56 minutes apart (2026-09-05) | the same problem, temperature, replicate and seed | [`runs/20260905T185407Z-0313`](runs/20260905T185407Z-0313) and [`runs/20260905T195009Z-18ac`](runs/20260905T195009Z-18ac) |
| Tasks calibration card v2 | the Poisson Tasks tool-calling harness on gpt-5-nano-2025-08-07, temperature 1.0 | 840 tasks × 5 attempts (2026-09-25) | attempts 0–1 against 2–4 of the same task | [poisson-labs/tasks](https://github.com/poisson-labs/tasks) at `befe30a`, `calibration/gpt-5-nano-2025-08-07/episodes.jsonl`, fetched and checked by `scripts/fetch_public.py` |

The two sets already public elsewhere are read from there, pinned by commit and sha256, rather
than copied: a reader can fetch them with one command, and a second copy would only be one more
thing to keep in step. The other two sets are stored here, byte for byte as they were written,
with the sha256 of every file in [`runs/SHA256SUMS`](runs/SHA256SUMS) (2,536 files, 50 MB).

On each set:

- **The re-run rule**, as the launch study defined it: take the first run's failing inputs (an
  input is a task and a replicate slot), look at the same input in the second run, and call
  the failure "fixed" when it did not fail; "within three" counts it fixed when any of three
  re-runs did not fail. 95% intervals are a percentile bootstrap over tasks (2,000 resamples,
  seed 0), because real failures cluster by task. ([`scripts/naive.py`](scripts/naive.py),
  [`scripts/consistency.py`](scripts/consistency.py))
- **Per-task consistency**: the failure rate *p*; *C*, the chance that a task which failed
  once fails again on another run; and κ = (C − p) / (1 − p), which is 0 when failures are pure
  chance and 1 when every task always or never fails. ([`scripts/consistency.py`](scripts/consistency.py))
- **Trace's comparison**: `poisson-trace compare` at the study's settings, the log-rank test
  stratified by task, unpaired, with a ceiling of 1.3 on the detection limit (the smallest
  hazard ratio the design could have detected). The calibration card's records carry no span
  trace, so Trace has nothing to place there.

Two of the sets are halves of one run. [`scripts/view.py`](scripts/view.py) reads a stored run
(or the card's JSON Lines file) as two halves, through Prove's own `Store`, in the process only;
nothing on disk changes.

## What was found

Every figure below is in the committed outputs under [`results/expected/`](results/expected),
which the rerun reproduces byte for byte. "One re-run" and "within three" are in each set's
`naive.json` and `consistency.json` (`overall.task_clustered_95`); *p*, *C* and κ in
`consistency.json` (`overall`); Trace's line in `compare.md` and `compare.json`
(`comparison`).

| Set | "fixed", one re-run | within three | *p* · *C* · κ | Trace on the same pair |
|---|---|---|---|---|
| τ²-bench, R.1 pair | 21 of 110 = **19.1%** (11.5 – 28.0) | 45 of 110 = 40.9% (26.7 – 55.9) | 0.555 · 0.792 · 0.53 | *too small to tell* (p = 0.521) |
| τ²-bench, T.4 arm A | 131 of 603 = **21.7%** (14.7 – 30.6) | 219 of 603 = 36.3% (26.0 – 48.8) | 0.582 · 0.787 · 0.49 | *no significant difference* (p = 0.879) |
| HumanEval | 153 of 1,338 = **11.4%** (7.6 – 16.1) | 373 of 1,338 = 27.9% (19.7 – 37.2) | 0.130 · 0.808 · 0.78 | *no significant difference* (p = 0.109) |
| Tasks calibration card | 158 of 479 = **33.0%** (28.5 – 38.1) | 214 of 479 = 44.7% (39.3 – 50.5) | 0.327 · 0.664 · 0.50 | none: no span trace |

By temperature on HumanEval (`results/expected/humaneval/consistency.json`, `groups`): at 0.0,
8.8% "fixed" on one re-run (κ 0.89); at 0.7, 14.2% (κ 0.67).

Read against the rules fixed before any of this was computed: on one re-run the interval lies
entirely below 0.5 on all four sets, so re-running does not call most failures fixed on these
agents; it lies above 0.10 on three sets and contains 0.10 on HumanEval; within three re-runs it
lies above 0.10 on all four (lowest lower bound 19.7%).

### Where a released Trace prints something different from the post

All four sets' counts, shares, intervals, *p*, *C* and κ match the post to every printed
digit, and Trace's verdicts and p-values match. Two things differ:

| Number | Post | `poisson-trace` 0.2.0 | Why |
|---|---|---|---|
| R.1 pair, detection limit | 1.457 | 1.603 | The post's limits were printed by a pre-release of Trace that used Schoenfeld's formula on the number of deaths (80% power, α = 0.05). Every release on PyPI (0.1.0a1, 0.1.0 and 0.2.0 were each run) computes the limit from the log-rank's own variance instead, which is larger when deaths are spread thinly over many tasks; Trace's CHANGELOG records the change. Schoenfeld's formula on the deaths 0.2.0 counts gives the post's figures exactly: 1.457 from 222 deaths, 1.175 from 1,204, 1.113 from 2,725. `scripts/check_numbers.py` prints both. The verdicts do not change. |
| T.4 arm A, detection limit | 1.175 | 1.210 | as above |
| HumanEval, detection limit | 1.113 | 1.268 | as above |
| R.1 pair, p | 0.522 | 0.521 | The stored value is 0.52147 in every version, the pre-release included, so it rounds to 0.521. The post prints 0.522. |

One more change in behaviour, not in a number: on the R.1 pair, *too small to tell* now exits
with status 0 where the pre-release exited 2 (`results/expected/tau2-r1/compare.exit`).

### HumanEval: what Trace's comparison did not see

One problem broke between the two HumanEval runs with nothing changed on the agent's side:
`HumanEval/129` failed 20 of 32 times in the first run and 32 of 32 in the second at
temperature 0.0, and 12 of 32 and 32 of 32 at 0.7. Trace's `compare`, a pooled test over the
whole distribution of failure times, reads *no significant difference* (p = 0.109) and could
not have seen a change that small. The runs are kept here as they were stored, drift included.

### HumanEval: the same pair as a control, checked with Prove

The two HumanEval runs are also a control: the same agent, run twice with nothing changed, on
328 conditions (a condition is one problem at one temperature). What Prove's check on them
shows:

> We ran one code agent twice, 56 minutes apart, on the same 164 HumanEval problems at two temperatures, 32 times each, with identical seeds and nothing changed on our side. Prove's paired comparison flagged 1 of the 328 conditions as failing more often in the second run: HumanEval/129 at temperature 0.7, which failed its tests 12 of 32 times, then 32 of 32. The same problem at temperature 0.0 went from 20 of 32 to 32 of 32, short of the flag. The other 163 problems showed no flagged change. The runs record that this problem changed, not why.

The command, from the repository root, with `poisson-prove==0.5.0` installed and no options:

```console
POISSON_PROVE_STORE=runs poisson-prove diff 20260905T185407Z-0313 20260905T195009Z-18ac
```

Its first line:

```text
higher  failed_assertion: 0 lower, 1 higher · crashed: 0 lower, 0 higher (paired test on shared seeds)
```

What that counts: an event is a run ending in a failed test (`failed_assertion`) or a crash
(`crashed`), each tested as its own event; the unit is a condition; the test is Prove's default
for runs that share seeds, the paired test (McNemar), with each condition flagged by
Benjamini-Hochberg at 0.05 over the 656 tests (the family-wise count, Holm, is the same 1). The
full output is [`results/expected/humaneval-control/prove-diff.txt`](results/expected/humaneval-control/prove-diff.txt);
the same command with `--plain --full`, which prints every condition's row and changes nothing
in the test, is [`prove-diff-full.txt`](results/expected/humaneval-control/prove-diff-full.txt)
beside it. `scripts/control.sh` writes both.

**Trace's fix-check on the same pair is a different method, and not the count above.**
`poisson-trace fix-check --inputs all` (Trace 0.2.0) reads the repeats of each input as
separate draws, not as pairs matched by seed, and tests each input with Fisher's exact test,
Benjamini-Hochberg at 0.05 over the 328 inputs. That unpaired reading has 2 of 328 inputs stand
out: `HumanEval/129` at temperature 0.0 and at 0.7. Its report and JSON are
[`fix-check.md`](results/expected/humaneval-control/fix-check.md) and
[`fix-check.json`](results/expected/humaneval-control/fix-check.json); `scripts/control.sh`
writes them too. The two methods agree on which problem moved; they differ on whether its
temperature 0.0 condition clears the flag, because the paired test uses the shared seeds and the
unpaired one does not.

Section 2 of `PREREGISTRATION-REAL-DATA.md` keeps, as it was pre-registered, what had been read
of this pair before it was written: one earlier test over all the conditions together. That is
a different statistic from a count of conditions; the count above is the one Prove's command
shows.

## Reproduce it

From a fresh clone, with Python 3.11 or 3.12, git, bash and network access (to fetch the
two public sets). No API key, no model call, about a minute on a laptop.

```console
git clone https://github.com/poisson-labs/trace-launch-study.git
cd trace-launch-study
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt

(cd runs && shasum -a 256 -c SHA256SUMS --quiet)   # or: sha256sum -c --quiet
python scripts/fetch_public.py
bash scripts/rerun.sh
python scripts/check_numbers.py
bash scripts/control.sh
```

`scripts/fetch_public.py` prints:

```text
tau2 R.1 pair: 402 files match, public/same-run-twice/runs
calibration card v2: sha256 matches, public/calibration/episodes.jsonl
```

`scripts/rerun.sh` and `scripts/control.sh` write `out/`, which equals `results/expected/`
file for file (`diff -r out results/expected` prints nothing). `scripts/check_numbers.py` prints one line per
number in the post (35 in all) beside the rerun's value, marks the four differences above as
explained, and ends:

```text
35 numbers checked; 0 unexpected
```

The tests do all of this in one command, plus a check of the stored runs' checksums and a scan
for local paths. `tests/test_control.py` makes a fresh virtualenv of its own, installs
`poisson-prove==0.5.0` and `poisson-trace==0.2.0` from PyPI into it, runs `scripts/control.sh`
and compares every file with `results/expected/humaneval-control/` byte for byte:

```console
python -m pip install pytest==9.2.0
python -m pytest
```

Checked on Python 3.11.7 and 3.12.13 with the versions in `requirements.txt`:
`poisson-prove==0.5.0`, `poisson-trace==0.2.0`, numpy 2.4.6, pandas 3.1.2, pyarrow 26.0.1,
scipy 1.17.1.

## What is in the repository

| Path | What it is |
|---|---|
| `runs/` | the T.4 run and the two HumanEval runs, each folder named as it was stored, with `SHA256SUMS` |
| `scripts/naive.py`, `scripts/view.py`, `scripts/consistency.py` | the analysis as it was run on 2026-09-28, with the edits listed below |
| `scripts/rerun.sh` | the pre-registered commands for the four sets, in order (from the runner that was used then; edits below) |
| `scripts/fetch_public.py` | fetches the R.1 pair and the calibration card from their public homes and checks them by sha256 |
| `scripts/check_numbers.py` | the post's real-data numbers beside the rerun's |
| `scripts/control.sh` | the HumanEval pair as a control: Prove's paired comparison and Trace's fix-check |
| `results/expected/` | the rerun's output with the packages above |
| `PREREGISTRATION.md` | the launch study's pre-registration, committed before any run (2026-09-28) |
| `PREREGISTRATION-REAL-DATA.md` | the real-data pre-registration, committed before any real-data outcome was computed (2026-09-28) |
| `tests/test_rerun.py`, `tests/test_control.py` | the rerun test; the control's test, from a fresh virtualenv |

The stored runs were written by Prove's pre-release, whose package was named `proofload`; that
name stays in the runs' manifests and trace schema (`proofload.trace/1`) and in the
pre-registration's commands. Released `poisson-prove` reads the runs as stored.

### Edits to the scripts that were run

The three analysis scripts were run on 2026-09-28 against the pre-release. Their sha256 as run
are in `PREREGISTRATION-REAL-DATA.md`, section 7. The changes, all needed to run them with the
released packages from this layout:

- `naive.py`: `from proofload.store import Store` became `from poisson_prove.store import Store`.
- `view.py`: `import proofload.store as _ps` became `import poisson_prove.store as _ps`; the path
  to `naive.py` now points beside `view.py` instead of to the launch study's folder; the comment
  above it says so.
- `consistency.py`: the docstring's first sentence names `PREREGISTRATION-REAL-DATA.md` as
  where the measures are defined.
- `rerun.sh` is the runner of 2026-09-28 (`run_real.sh`) ported from zsh to bash. It reads the
  R.1 pair from its own store (`R1`), takes `poisson-trace` from `PATH` (or `TRACE`), uses
  relative paths with defaults, hashes the card with Python instead of `shasum`, and leaves out
  the last step, the consistency measure on the launch study's synthetic runs, whose store is
  not in this repository. The four real sets' commands, their arguments and their order are
  unchanged.

The edits to the two pre-registrations are listed at the top of each file.

## What this cannot show

- **Agents in general.** Three OpenAI models, two tool-using agents and one thin code loop, at
  temperatures 0, 0.7 and 1.0. A different agent can sit outside 11% to 33%.
- **A real fix.** No set holds an agent before and after a real change on the same inputs;
  this measures how often re-running "fixes" a failure when nothing changed.
- **The synthetic study.** The post's synthetic figures (73% and 98% on an agent that fails by
  pure chance, the planted change and the 200 null pairs) come from the launch study's
  synthetic runs, which are not in this repository. `PREREGISTRATION.md` is here because the
  real-data pre-registration is an addendum to it.
- **Trace on the calibration card.** Its records have no span trace, so it has the re-run rule
  and the consistency measure only.
- **Why HumanEval/129 changed.** The runs record that it did, not why.

## Citation

```bibtex
@misc{poissonlabs2026tracelaunchstudy,
  title        = {11\% to 33\%: re-running failing inputs on unchanged agents},
  author       = {{Poisson Labs}},
  year         = {2026},
  howpublished = {\url{https://poissonlabs.ai/research/trace-launch-study/}},
  note         = {Runs and analysis: \url{https://github.com/poisson-labs/trace-launch-study}}
}
```

## License

MIT; see [`LICENSE`](LICENSE). Third-party content in the stored runs, and the terms of the
two fetched sets, are listed in [`NOTICE`](NOTICE).
