different  failures come sooner after the change

# Poisson Trace · compare · tasks-trace-launch-study@v1 2026-09-28 d (before) and tasks-trace-launch-study@v1 2026-09-28 f (after)

## Summary

- Compared: before tasks-trace-launch-study@v1 2026-09-28 d against after tasks-trace-launch-study@v1 2026-09-28 f, on the same 50 inputs: 2,000 tries each. A try counts as failed when it ended wrong_state.
- Question: Turn by turn, among tries still going, did the after version fail more or less often? You asked to see that rate change 1.3-fold, either way.
- Answer: Failures come sooner. 693 of 2,000 tries failed after and 532 of 2,000 before; if each input failed equally often under both versions, a gap at least this big, either way, would turn up less than once in 1,000 (counting tries as independent); after against before, the per-turn failure rate is 1.45 times as high (1.28 to 1.63).
- Next: Compare how often each version fails overall: `poisson-trace fix-check "tasks-trace-launch-study@v1 2026-09-28 d" "tasks-trace-launch-study@v1 2026-09-28 f" --store synthetic/runs --event wrong_state --inputs all --max-mde X`, choosing X before you look.

## Before you act on this

- They started 7 s apart. Trace can't tell whether they were run side by side, so anything else that changed between them (the provider, the model behind the API, the day) may be part of the difference, in either direction.
- Both runs name the same target (tasks-trace-launch-study@v1); Trace can't tell what differs between them, only what you tell it.
- A try that finished without failing counts as still going up to its last turn, so this mixes how often and how early tries fail. Tries of the same input are counted as separate chances; if they are near copies, this is more confident than it should be.
- A 1.19-fold change means the per-turn failure rate among tries still going rises 1.19 times, or falls to 0.84 of what it was; it is not the ratio of the failure counts.
- This asks whether failures come sooner or later among tries still going. Whether a version fails more often overall is fix-check's question, and on the same two runs the two can read differently.
- Before putting the difference down to the version, run both versions side by side.

## Run A (before)

- run: tasks-trace-launch-study@v1 2026-09-28 d (20260928T195532Z-4e4e) · target: tasks-trace-launch-study@v1 · t_unit: turns · status: complete · no cap
- Prove's tally: rows 2,000 · with outcome 2,000 · no outcome 0 · timed out 0 · infra 0 · other 0
- placement: placed 2,000 · died 532 · ended 1,468 · timed out 0 · capped 0 · excluded 0
- events: wrong_state

## Run B (after)

- run: tasks-trace-launch-study@v1 2026-09-28 f (20260928T195539Z-d1d7) · target: tasks-trace-launch-study@v1 · t_unit: turns · status: complete · no cap
- Prove's tally: rows 2,000 · with outcome 2,000 · no outcome 0 · timed out 0 · infra 0 · other 0
- placement: placed 2,000 · died 693 · ended 1,307 · timed out 0 · capped 0 · excluded 0
- events: wrong_state

## Comparison

log-rank, stratified by config cell over 50 common cells (excluded: 0 in A only, 0 in B only), unpaired; α = 0.05.

| arm | placed | died | observed | expected |
|---|---|---|---|---|
| A (before) | 2,000 | 532 | 532 | 630.266 |
| B (after) | 2,000 | 693 | 693 | 594.734 |

statistic: χ² = 36.345 on 1 d.f., variance 265.687, p = 1.65e-09
direction: runs die later in A (before) than in B (after): runs die earlier in B
hazard ratio, after against before: 1.45 (1.28 to 1.63, 95%); Peto's one-step estimate from the observed, expected and variance above

The test compares, step by step, the failure rate among tries still going; the rows by step below and the curves `poisson-trace where` draws give the share of tries failed by a step. A version whose tries finish sooner can differ in one and not the other.

Share of tries not yet failed by a step (Aalen-Johansen, finishing and timing out as ends of their own); band: bootstrap 95%, resampling inputs, both runs' tries on an input drawn together, B = 2,000, seed = 0.

not yet failed by step 1: after 0.789, before 0.897, after minus before -0.108 (-0.130 – -0.086)
not yet failed by step 2: after 0.711, before 0.807, after minus before -0.096 (-0.123 – -0.070)
not yet failed by step 3: after 0.653, before 0.734, after minus before -0.081 (-0.110 – -0.051)

### Per step

cause-specific log-rank, stratified by config cell, deaths of other steps censored at their step; Benjamini–Hochberg at q = 0.05.

| step | deaths A | deaths B | χ² | p | q | could not have detected a hazard ratio below |
|---|---|---|---|---|---|---|
| measure | 146 | 114 | 1.162 | 0.281 | 0.422 | 1.441 |
| review | 206 | 422 | 88.321 | 5.56e-21 | 1.67e-20 | 1.276 |
| sample | 180 | 157 | 0.029 | 0.865 | 0.865 | 1.382 |

could not have detected a hazard ratio below 1.188 (from the log-rank's own information, its variance 265.687 over the common cells; 80% power, α = 0.05)

**different: runs die earlier in B (after) than in A (before) (log-rank, stratified by cell, p = 1.65e-09)**

## Failures by kind

Each failed try's kind of failure, by the built-in rules; the same rules classified both runs. Counts, not a test: the verdict above is about all failures together.

| kind | A | A share | B | B share | change |
|---|---|---|---|---|---|
| tool_error | 532 | 26.6% | 693 | 34.6% | +8.0 points |
| all failures | 532 | 26.6% | 693 | 34.6% | +8.0 points |

of 2,000 tries of A and 2,000 of B; a try has one kind

For the share of runs that fail, input by input, and the inputs that changed: poisson-trace fix-check A B --inputs all

## What this cannot say

- The step index is where the run stopped, not why. A run that died at a tool step may have gone wrong three steps earlier.
- Capped runs are censored at their last recorded step. If they would have died soon after, the curve is optimistic by that much. A run that timed out ends where it stopped, counted beside the kinds and not as a death; the header counts both.
- Excluded rows are not on the curve; the header counts them by reason.
- On one run, this is a description. Only a comparison of two stored runs on the same cells says whether anything moved, and only within what it could not have detected.

next: poisson-trace fix-check "tasks-trace-launch-study@v1 2026-09-28 d" "tasks-trace-launch-study@v1 2026-09-28 f" --store synthetic/runs --event wrong_state --inputs all
