too small to tell  too few failures to see a 1.3-fold change

# Poisson Trace · compare · tasks-trace-launch-study@v1 2026-09-28 a (before) and tasks-trace-launch-study@v1 2026-09-28 b (after)

## Summary

- Compared: before tasks-trace-launch-study@v1 2026-09-28 a against after tasks-trace-launch-study@v1 2026-09-28 b, on the same 50 inputs: 100 tries each. A try counts as failed when it ended wrong_state.
- Question: Turn by turn, among tries still going, did the after version fail more or less often? You asked to see that rate change 1.3-fold, either way.
- Answer: Can't tell yet. 20 of 100 tries failed after and 28 of 100 before; by Trace's estimate these tries would catch a 2.31-fold change in that rate 4 times in 5, and you asked about 1.3-fold; after against before, the per-turn failure rate is 0.78 times as high (0.43 to 1.39).
- Next: Run each version 25 times on each of these 50 inputs with your own harness, then run `poisson-trace compare` on the two new runs.

## Before you act on this

- They started 0 s apart. Trace can't tell whether they were run side by side, so anything else that changed between them (the provider, the model behind the API, the day) may be part of the difference, in either direction.
- Both runs name the same target (tasks-trace-launch-study@v1); Trace can't tell what differs between them, only what you tell it.
- A try that finished without failing counts as still going up to its last turn, so this mixes how often and how early tries fail. Tries of the same input are counted as separate chances; if they are near copies, this is more confident than it should be.
- A 2.31-fold change means the per-turn failure rate among tries still going rises 2.31 times, or falls to 0.43 of what it was; it is not the ratio of the failure counts.
- This asks whether failures come sooner or later among tries still going. Whether a version fails more often overall is fix-check's question, and on the same two runs the two can read differently.
- The 25 times per input is an estimate from these runs' failure rates. Even with good estimates, about half of runs built to it end up a little too small. Make it a fresh run, judged on its own.
- If a 2.31-fold change is the smallest that matters to you, and you would have said so before seeing this, `--max-mde-hr 2.311` accepts this design as it stands. That changes the label only, not the evidence.

## Run A (before)

- run: tasks-trace-launch-study@v1 2026-09-28 a (20260928T195529Z-fb61) · target: tasks-trace-launch-study@v1 · t_unit: turns · status: complete · no cap
- Prove's tally: rows 100 · with outcome 100 · no outcome 0 · timed out 0 · infra 0 · other 0
- placement: placed 100 · died 28 · ended 72 · timed out 0 · capped 0 · excluded 0
- events: wrong_state

## Run B (after)

- run: tasks-trace-launch-study@v1 2026-09-28 b (20260928T195530Z-33e9) · target: tasks-trace-launch-study@v1 · t_unit: turns · status: complete · no cap
- Prove's tally: rows 100 · with outcome 100 · no outcome 0 · timed out 0 · infra 0 · other 0
- placement: placed 100 · died 20 · ended 80 · timed out 0 · capped 0 · excluded 0
- events: wrong_state

## Comparison

log-rank, stratified by config cell over 50 common cells (excluded: 0 in A only, 0 in B only), unpaired; α = 0.05.

| arm | placed | died | observed | expected |
|---|---|---|---|---|
| A (before) | 100 | 28 | 28 | 25.167 |
| B (after) | 100 | 20 | 20 | 22.833 |

statistic: χ² = 0.717 on 1 d.f., variance 11.194, p = 0.397
direction: runs die earlier in A (before) than in B (after): runs die later in B
hazard ratio, after against before: 0.78 (0.43 to 1.39, 95%); Peto's one-step estimate from the observed, expected and variance above

The test compares, step by step, the failure rate among tries still going; the rows by step below and the curves `poisson-trace where` draws give the share of tries failed by a step. A version whose tries finish sooner can differ in one and not the other.

Share of tries not yet failed by a step (Aalen-Johansen, finishing and timing out as ends of their own); band: bootstrap 95%, resampling inputs, both runs' tries on an input drawn together, B = 2,000, seed = 0.

not yet failed by step 1: after 0.940, before 0.940, after minus before 0.000 (-0.070 – 0.060)
not yet failed by step 2: after 0.900, before 0.860, after minus before 0.040 (-0.060 – 0.130)
not yet failed by step 3: after 0.800, before 0.720, after minus before 0.080 (-0.030 – 0.190)

### Per step

cause-specific log-rank, stratified by config cell, deaths of other steps censored at their step; Benjamini–Hochberg at q = 0.05.

| step | deaths A | deaths B | χ² | p | q | could not have detected a hazard ratio below |
|---|---|---|---|---|---|---|
| measure | 14 | 10 | 0.182 | 0.670 | 1.000 | 3.302 |
| review | 6 | 6 | 0.000 | 1.000 | 1.000 | 5.040 |
| sample | 8 | 4 | 1.247 | 0.264 | 0.792 | 5.511 |

could not have detected a hazard ratio below 2.310 (from the log-rank's own information, its variance 11.194 over the common cells; 80% power, α = 0.05)

**too small to tell: could not have detected a hazard ratio below 2.310, and 1.3 was asked for**

## Failures by kind

Each failed try's kind of failure, by the built-in rules; the same rules classified both runs. Counts, not a test: the verdict above is about all failures together.

| kind | A | A share | B | B share | change |
|---|---|---|---|---|---|
| tool_error | 28 | 28.0% | 20 | 20.0% | -8.0 points |
| all failures | 28 | 28.0% | 20 | 20.0% | -8.0 points |

of 100 tries of A and 100 of B; a try has one kind

## Guidance

- tries: 25 per input per version on these 50 inputs would bring the detectable hazard ratio to 1.3: the log-rank's expected information there, 117.6, reaches the 114.0 that 1.3 needs; this design has 2
- ceiling: --max-mde-hr 2.311 accepts this design as it stands

These numbers assume each input fails and finishes, step by step, at the rates these two runs show (no change between the versions), and that the next runs are on the same inputs. It is a guide to the next design and not a promise about it: a design built to the number has an expected limit at the ceiling asked for, so about half the time its own limit will land a little above.

For the share of runs that fail, input by input, and the inputs that changed: poisson-trace fix-check A B --inputs all

## What this cannot say

- The step index is where the run stopped, not why. A run that died at a tool step may have gone wrong three steps earlier.
- Capped runs are censored at their last recorded step. If they would have died soon after, the curve is optimistic by that much. A run that timed out ends where it stopped, counted beside the kinds and not as a death; the header counts both.
- Excluded rows are not on the curve; the header counts them by reason.
- On one run, this is a description. Only a comparison of two stored runs on the same cells says whether anything moved, and only within what it could not have detected.

next: poisson-trace fix-check "tasks-trace-launch-study@v1 2026-09-28 a" "tasks-trace-launch-study@v1 2026-09-28 b" --store synthetic/runs --event wrong_state --inputs all
