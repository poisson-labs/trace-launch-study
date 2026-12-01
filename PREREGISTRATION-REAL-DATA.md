<!--
Published copy of the launch study's real-data pre-registration, written and committed on
2026-09-28 before any of its outcomes was computed. The text is unchanged except for the edits
listed here.
-->

# About this copy

This is the real-data addendum's pre-registration as it was committed before any real-data
outcome was computed (sha256 of the filed file: `b4bf847ec8c58be2572a6f6c5fdacdfdf2a7a90389bf15852b04f9689f2c5391`). Its parent is
`PREREGISTRATION.md`. The scripts it names are in `scripts/` (see the README for the edits
made to them); `inventory.md` is not published.

Edits made for publication, 15 in all, none to a definition, threshold, count, result or date:

- Opening note: who wrote it and a link to internal notes, replaced with a plain line.
- §2: the inventory is said to be unpublished, and why.
- §2: the name of the project's internal log, replaced by "the project's working notes".
- §2: an internal name for the pilot's last analysis, replaced by "the pilot's closing analysis".
- §2: the name of the internal log again, replaced by "working notes".
- §2: a phrase naming who wrote this document, replaced by "the author".
- §3.1, set 4: an internal path to the card's file, replaced by its public copy's path.
- §3.1: a reference to an internal task board, replaced by "published in the Tasks repository".
- §3.2: the inventory is said to be unpublished.
- §3.2: an internal name for a set of demo agents, replaced by "demo agents".
- §3.2: an internal project name, replaced by a description.
- §3.2: four internal project names, replaced by descriptions.
- §4.4: the internal name for the pilot's last analysis.
- §5: three local paths, replaced by descriptions.
- The closing line of links to internal notes, removed.
- The front matter (title, type, status, date, the parent's location, tags) is removed.

---

# Trace Launch Study, real-data addendum: pre-registration

> **Written** on 2026-09-28, for the post that went out with Poisson Trace on 2026-10-01. Read
> only: Trace main `6d57397`, Prove main `98dc6af`, Tasks main `232b61b`; the lab's standing
> rules for studies.
>
> **Why a separate file.** The parent pre-registration says a change is a dated addendum under
> its §13. Its bytes are recorded in the launch study's `evidence/digests.txt` and the study is
> closed, so this addendum lives beside it rather than inside it, and the parent is not
> touched. It governs only the real-data computation; nothing here changes a figure of the
> synthetic study.
>
> **Spend: $0.00.** No model call, no network. Every run read here was stored before today's
> launch study existed.

## 1. The question

The launch study showed, on a synthetic agent whose every failure is pure chance, that the
naive "re-run validation" rule calls most failures "fixed" on an agent where nothing changed
(73.3% on one re-run, 98.3% within three). The strongest criticism: real agents fail partly
*consistently* on the same input, so on a real agent re-running a failing input mostly fails
again and re-run validation should look much better. This addendum measures that on every
stored set of real agent runs on this machine where the same agent, unchanged, ran the same
inputs more than once, and fixes, before any of its outcomes is computed, what would count as
supporting or weakening the claim.

## 2. What was read before this was written, exactly

Disclosed because some of it bears on the outcome.

- **The inventory** (`inventory.md`, kept with the study's working notes and not published,
  because it names unrelated internal projects; §3.2 summarizes it): for every stored Prove run on the
  machine, its target, backend, status, salt, cell and replicate counts, and **its outcome
  totals** (e.g. "unsolved 110, solved 90"). Totals per run, not per task, and not the pairing
  the naive rule or the consistency measure use.
- **Published results on the sets of §3.1**, from the project's working notes, the R.1
  pre-registration and the calibration card:
  - The tau2 R.1 pair's paired 2×2: of R's 110 unsolved episodes, 21 were solved at the same
    (task, replicate, seed) in R′, and 89 were not; R.1's "different-seed disagreement" was
    23.3% against the same-seed 22.0%. **So set 1's one-re-run figure is already known: 21 of
    110.** It is recomputed here by the launch study's own rule, not assumed, and the set is
    kept because §3's rule keeps it, not because of the figure.
  - Trace's verdict on the same pair: *too small to tell* (p 0.521, limit 1.457), in the launch
    study's `evidence/tau2/`.
  - The golden-pilot HumanEval pair: Prove's `diff` on it (the pilot's closing analysis) rejected
    "no cell changed" at p = 0.002, driven by one problem, `HumanEval/129`, which went from
    failing 20 of 32 to 32 of 32 at temperature 0.0 and 12 of 32 to 32 of 32 at 0.7 between the
    two runs with nothing changed on our side; a 0.4-point mean shift in `failed_assertion`.
  - T.4 arm A's pass rate by task family (working notes, 2026-09-17): 0.536, 0.403, 0.225.
  - The calibration card v2's strict pass@1 per arm (its README and card: depth levels 0.547,
    0.397, 0.237, 0.177, 0.870; distractor levels 0.917 to 0.960). The card also prints pass@2
    and pass@5 per arm, which bear on consistency; the author saw only that those columns
    exist, not their values.
- **The search's report** of other stores (`inventory.md`), which gave per-arm pass totals for
  three of the card's arms (164, 261 and 288 of 300).
- **Structural reads only, no outcome:** which runs carry a span trace; the cell count of the
  T.4 halves (47 complete cells, 1,034 rows per half); the set of outcome labels each T.4 half
  carries (all four in both); what each rollout's seed controls (§3).
- **The scripts were tested** on the launch study's throwaway pilot store (five tasks × 200,
  the pilot of the parent §4): naive.py and `consistency.py` agree, the view splits a run and
  Trace compares the halves. On the real sets only structure was read (cell and row counts
  through the view, the label sets). No real set's outcome was computed by a test.

Nothing else: no per-task table, no naive share, no consistency figure, no Trace verdict on
sets 2 or 3, and nothing from set 4 beyond §2's pass rates.

## 3. The real sets: the rule, then the list

**The rule, applied to every stored run found (§3.2 lists all of them):** a set is used when

1. **Real:** every episode is a real model call through the agent's own loop; not scripted,
   not a replay of a recorded tape, not a fake.
2. **An LLM agent:** a model-driven loop with tools or a simulated user. The claim is about
   such agents (the Engine v2 post's subject).
3. **The same agent, unchanged:** the same target, code, model id and configuration on every
   repeat. Provider-side drift between repeats is not a change on our side and does not
   disqualify: it is what "unchanged" means in practice.
4. **The same input repeated:** the task is fixed by Prove's config cell and the per-episode
   seed drives only the agent's (and simulated user's) randomness, so another replicate of the
   same cell is the same input run again. A set whose seed generates the task instance fails.
5. **Paired:** two stored runs over the same cells, or one run with at least 5 repeats per
   cell, read as two halves (§4.2), so that A′ holds at least three re-runs of every input.
6. **Enough failures:** at least **20** failing inputs in the A side that have a paired row, so
   a share has a 95% interval narrower than about ±0.2 and can be told from 0.5.
7. **Trace can place the rows:** the episodes carry a span trace (otherwise Trace has no clock
   and no verdict). A set that meets 1–6 but not 7 is reported for the naive rule and
   consistency only, marked so.
8. **Valid by its own record:** not marked stale or invalid by the project that produced it.

### 3.1 Used

| # | Set | Runs | Agent, model | Inputs | Repeats | Date | Seeds |
|---|---|---|---|---|---|---|---|
| 1 | **tau2 R.1 pair** | `20260915T210140Z-4847` (A) · `20260915T211148Z-965d` (A′) | τ²-bench airline agent and user simulator, `gpt-4.1-mini-2025-04-14`, temperature 0 on both sides | 50 tasks | 4 per run, 8 in all | 2026-09-15, ten minutes apart | same salt: each pair at an identical OpenAI `seed` |
| 2 | **tau2 T.4 arm A, halves** | `20260917T142935Z-10b3`, replicates 0–21 (A) vs 22–43 (A′) | the same unpatched `tau2_pilot.rollout:rollout`, same model and temperature | 47 tasks (its complete cells) | 22 per half, 44 in all | 2026-09-17 | one fresh seed per replicate |
| 3 | **golden-pilot HumanEval pair** | `20260905T185407Z-0313` (A) · `20260905T195009Z-18ac` (A′) | a thin tool loop (`run_tests`, `submit`) on `gpt-4o-mini-2024-07-18` | 164 HumanEval problems × temperature {0.0, 0.7} = 328 cells | 32 per run, 64 in all | 2026-09-05, 56 minutes apart | same salt: identical `seed` per pair |
| 4 | **Tasks calibration card v2, halves** | the card's `episodes.jsonl` (byte-identical to the Tasks repository's `calibration/gpt-5-nano-2025-08-07/episodes.jsonl`), attempts 0–1 (A) vs 2–4 (A′) | the Tasks tool-calling harness on `gpt-5-nano-2025-08-07`, temperature 1.0, reasoning effort low | 840 tasks (14 arms × 60) | 5 attempts | 2026-09-25 | no sampling seed; the task is fixed by its id |

Why each passes, in one line: 1 and 3 are two complete runs of one target over byte-identical
sweep files; 2 is the stock agent of T.4's arm A (the guardrail arm B was never run), whose
missing cells (task 47 at 5 of 44, two tasks never attempted, and the three declared
instrument cells with no task) have no pairing and are left out by the view's complete-cell
rule, not by outcome; 4 is the published card (published in the Tasks repository),
five attempts of the same prompt per task. **Set 4 fails rule 7**: its episodes are the card's
per-episode records, not a Prove store, and carry no span trace, so Trace has nothing to place
and no verdict is reported for it; the naive rule and consistency are.

### 3.2 Dropped, each by the rule

Every stored run and the rule that drops it is in `inventory.md` (not published). In short:
the 2026-09-13 tau2 smokes (partial single rows; the complete pair has 10 tasks × 1, 6
failing inputs and no trace: rules 5, 6, 7); the 2026-09-15 partial `50ce` (rule 5); the
2026-09-17 `2b2d`, which is the patched guardrail agent (rule 3); the golden-pilot smokes and
credit checks (rule 6) and the aborted `0b90`, where no episode reached the model (rule 1); the
demo agents' replays, which answer from a recorded tape (rule 1), and its recordings, one run
per app at 2–3 repeats with at most 7 failures (rules 5, 6); a memory-layer demo's agent runs, whose
seed generates the task history so no input repeats (rule 4), and its retrieval runs, which
call no model (rule 1); the calibration card v1, marked STALE by its own gate (rule 8);
a locomotion policy and a probability classifier (not LLM agents, rule 2); an agent arena (no
pass/fail, differing scenario seeds, rule 4); a minimal agent loop (one episode per arm, harness changed, rules 3, 5); test and
scripted stores (rule 1).

## 4. Definitions, fixed now

### 4.1 The naive rule, exactly as the launch study defined it

From the parent §7, unchanged and run by the same file (`study/scripts/naive.py`, sha256 in
§7): an input is a (cell, replicate index); the failing inputs are A's rows whose outcome is an
event; **fixed on one re-run** when A′'s row at the same (cell, replicate) is not an event;
**fixed within three re-runs** when any of A′'s rows at replicates j, j+1, j+2 (mod R) of that
cell is not an event. Shares with Wilson 95% intervals, as the parent printed them.

**Added here, because real failures cluster by task:** a task-clustered 95% interval
(percentile bootstrap over cells, 2,000 resamples, numpy seed 0) on both shares. It is the
interval this addendum reads (§6); the Wilson interval is printed beside it for comparability
with the launch study.

### 4.2 Halves of one run (sets 2 and 4)

A read-only view of the stored run (`scripts/view.py`): the complete cells only (exactly R
rows, every one with an outcome); the first ⌊R/2⌋ replicates as A and the rest as A′, the
index rebased so that A's replicate j pairs with A′'s replicate j. Set 2 (R = 44): 0–21 vs
22–43, so j pairs with j + 22. Set 4 (R = 5): attempts 0–1 vs 2–4, so attempt 0 pairs with 2
and 1 with 3, and "within three" reads all three of A′'s attempts. The same code paths then run: naive.py and Trace's
own `compare` read the halves through Prove's `Store` API, which the view replaces in the
process only. Set 4's file is read by the same view as a run whose cell is the task id, whose
replicate is the attempt and whose outcome is the card's `label`. No file of Trace or Prove changes; no byte of the store is written. Trace's header
`tally` for the halves is the whole run's (it appears in the header only).

### 4.3 Per-task consistency

Pooled over every episode of the set (both runs, or both halves), per cell c with n_c episodes
and f_c failures:

- **p**, the failure rate, Σ f_c / Σ n_c.
- **C, the repeat-failure probability**: given one failed episode of a task, the chance another
  episode of the same task fails, Σ f_c (f_c − 1) / Σ f_c (n_c − 1).
- **κ = (C − p) / (1 − p)**: 0 when failures are pure chance at one rate (the synthetic agent,
  by construction), 1 when every task either always fails or never does.
- The count of cells that always fail, never fail, or are mixed, and the share of all failures
  that sit in always-failing cells.
- Task-clustered 95% intervals as §4.1.

Under pure chance, the naive one-re-run share is about 1 − p; with consistent failures it is
about 1 − C. The same measures are computed on the launch study's large synthetic A / A′ as the
controlled check.

**Reading of κ, fixed now (descriptive):** below 0.2 "mostly random", 0.2 to 0.6 "partly
consistent", above 0.6 "mostly consistent".

### 4.4 Events

Set 1: `unsolved` (as the parent §9). Set 2: every stored outcome but `solved` (`unsolved`,
`max_steps`, `too_many_errors`). Set 3: `failed_assertion` and `crashed` (the pilot's closing
analysis's events for this pair). Set 4: every label but `passed` (`overshoot`, `wrong_state`,
`collateral_mutation`, `malformed_call`), which is the card's strict failure (`strict` is
false exactly when the label is not `passed`, checked on all 4,200 rows). The naive rule, consistency and Trace use the same events per set.

### 4.5 Trace's comparison settings

As the parent's tau2 comparison: `poisson-trace compare A A′ --event … --max-mde-hr 1.3`, α at
its default 0.05, `--by` at its default (`kind`), the log-rank stratified by config cell,
unpaired; the verdict, p and the detection limit (minimum detectable hazard ratio) as Trace
prints them, exit code kept. The first `compare` per set is the one reported.

## 5. The commands

`scripts/run_real.sh`, run once, in the launch study's venv, with
`RUNS` the store holding sets 1 to 3, `SYN` the launch study's own store,
`LS=` the launch study folder, `OUT=real-data/evidence`, `CARD=` set 4's file. It runs, per set: Trace `compare`
(JSON and markdown), naive.py, `consistency.py` (which recomputes naive.py's counts and refuses
if they differ); then `consistency.py` on the synthetic large A / A′. Set 3's consistency is
also broken down by temperature and set 4's by arm; these breakdowns are descriptive and read
no rule of §6. Nothing is re-run because of what it showed; a script error
is fixed and the whole script re-run, and both runs are reported.

## 6. What would support or weaken the claim, fixed now

The claim as the launch study's write-up states it: **re-run validation calls most failures
"fixed" on an agent where nothing changed.** Per set, on the one-re-run share's task-clustered
95% interval:

| Reading | When |
|---|---|
| **Supports** the claim as stated | the interval lies entirely above 0.5 |
| **Weakens** it: most failures come back failing | the interval lies entirely below 0.5 |
| Undecided | the interval contains 0.5 |

And the weaker claim the launch study also makes, that **re-run validation reports fixes that
do not exist and has no control to tell them from real ones**:

| Reading | When |
|---|---|
| **Supports** the weak claim | the one-re-run interval lies entirely above 0.10: at least one failure in ten "fixed" by nothing |
| **Refutes** it | the interval lies entirely below 0.10: on this agent re-running is rarely fooled |
| Undecided | the interval contains 0.10 |

The same two tables are read for **within three re-runs**, the "keep testing until it passes"
form, and reported beside.

**Across sets:** the claim as stated *holds on real data* only if it is supported on every used
set; it *does not hold* if it is weakened on every used set; otherwise the result is mixed and
the report says which sets go which way and gives κ for each. The same for the weak claim. If
real failures are mostly consistent and the naive rule does well, the report says so plainly
and the post changes.

**Trace:** reported per set as it comes out. On an unchanged pair, *different* is either a
false alarm or real drift; on set 3 one drifted cell is already known (§2), so a *different*
there is read against it, not explained away.

## 7. Digests of the files this addendum runs

sha256, as committed with this document:

| File | sha256 |
|---|---|
| `study/scripts/naive.py` (the launch study's, sealed at `4e660d6`, unchanged) | `7e9b64d3f6bcf0c3331f21cdfeac0dc51fa203ed03978dbb5ecced884f98636f` |
| `real-data/scripts/view.py` | `7952d3e67453cb073f5b2bc412d02ce65d41ba1767b771493be06618f7aa7893` |
| `real-data/scripts/consistency.py` | `70f083a837bd9cb77e942c5eaa0e2ec8d1afe8bbaad3d838cbc9f44c05ca92a8` |
| `real-data/scripts/run_real.sh` | `694707b6164ee95e13a503baed5dae92bb9460e030c99c3bd4f8c49533ed1fee` |
| `real-data/inventory.md` | `429e71864debfded7e834c5af5dbbdf82d5419607c2deeeebdd135ac35e8bf3e` |
| set 4's `episodes.jsonl` | `0f884a2929c015b26889c1be146093bae05fae1bf5ff860a2fe0c29b9fbddf39` |

The chart script is written after the results and draws only from `real-data/evidence/`; it is
not an analysis decision and is not locked here.

## 8. What this cannot show

- **A real fix.** No stored set holds a real agent before and after a real change with the
  same inputs repeated; the tau2 guardrail arm B was never run. So this measures the naive
  rule's false-fix rate on unchanged real agents, not its hit rate on a real fix.
- **Agents in general.** Three agents on three OpenAI models: temperature 0 (sets 1 and 2, and
  half of set 3), 0.7 (half of set 3) and 1.0 (set 4). Temperature 0 is the most consistent a hosted model is
  asked to be; production agents often run warmer.
- **Engine v2 itself**, as the parent §11 says.
