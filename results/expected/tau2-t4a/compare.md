no significant difference  the gap could be chance

# Poisson Trace · compare · tau2-airline 2026-09-17 b (before) and tau2-airline 2026-09-17 c (after)

## Summary

- Compared: before tau2-airline 2026-09-17 b against after tau2-airline 2026-09-17 c, on the same 47 inputs: 1,034 tries each. A try counts as failed when it ended max_steps, too_many_errors or unsolved.
- Question: Step by step, among tries still going, did the after version fail more or less often? You asked to see that rate change 1.3-fold, either way.
- Answer: No clear change. 601 of 1,034 tries failed after and 603 of 1,034 before; by Trace's estimate these tries would catch a 1.21-fold change in that rate 4 times in 5, so a smaller change could be hiding; after against before, the per-step failure rate is 0.99 times as high (0.87 to 1.13).
- Next: Compare how often each version fails overall: `poisson-trace fix-check "tau2-airline 2026-09-17 b" "tau2-airline 2026-09-17 c" --store runs --event unsolved --event max_steps --event too_many_errors --inputs all --max-mde X`, choosing X before you look.

## Before you act on this

- They started 0 s apart. Trace can't tell whether they were run side by side, so anything else that changed between them (the provider, the model behind the API, the day) may be part of the difference, in either direction.
- Both runs name the same target (tau2-airline/gpt-4.1-mini-2025-04-14@v0); Trace can't tell what differs between them, only what you tell it.
- A try that finished without failing counts as still going up to its last step, so this mixes how often and how early tries fail. Tries of the same input are counted as separate chances; if they are near copies, this is more confident than it should be.
- A 1.21-fold change means the per-step failure rate among tries still going rises 1.21 times, or falls to 0.83 of what it was; it is not the ratio of the failure counts.
- This asks whether failures come sooner or later among tries still going. Whether a version fails more often overall is fix-check's question, and on the same two runs the two can read differently.

## Run A (before)

- run: tau2-airline 2026-09-17 b (t4a-reps00-21) · target: tau2-airline/gpt-4.1-mini-2025-04-14@v0 · t_unit: steps · status: partial · cap: 1,000 spans
- Prove's tally: rows 2,205 · with outcome 2,073 · no outcome 132 · timed out 0 · infra 0 · other 132
- placement: placed 1,034 · died 603 · ended 431 · timed out 0 · capped 0 · excluded 0
- events: max_steps, too_many_errors, unsolved

## Run B (after)

- run: tau2-airline 2026-09-17 c (t4a-reps22-43) · target: tau2-airline/gpt-4.1-mini-2025-04-14@v0 · t_unit: steps · status: partial · cap: 1,000 spans
- Prove's tally: rows 2,205 · with outcome 2,073 · no outcome 132 · timed out 0 · infra 0 · other 132
- placement: placed 1,034 · died 601 · ended 433 · timed out 0 · capped 0 · excluded 0
- events: max_steps, too_many_errors, unsolved

## Comparison

log-rank, stratified by config cell over 47 common cells (excluded: 0 in A only, 0 in B only), unpaired, though the runs share a run_salt; α = 0.05.

| arm | placed | died | observed | expected |
|---|---|---|---|---|
| A (before) | 1,034 | 603 | 603 | 600.764 |
| B (after) | 1,034 | 601 | 601 | 603.236 |

statistic: χ² = 0.023 on 1 d.f., variance 215.652, p = 0.879
direction: runs die earlier in A (before) than in B (after): runs die later in B
hazard ratio, after against before: 0.99 (0.87 to 1.13, 95%); Peto's one-step estimate from the observed, expected and variance above

The test compares, step by step, the failure rate among tries still going; the rows by step below and the curves `poisson-trace where` draws give the share of tries failed by a step. A version whose tries finish sooner can differ in one and not the other.

### Per kind

cause-specific log-rank, stratified by config cell, deaths of other kinds censored at their step; Benjamini–Hochberg at q = 0.05.

| kind | deaths A | deaths B | χ² | p | q | could not have detected a hazard ratio below |
|---|---|---|---|---|---|---|
| llm | 603 | 601 | 0.023 | 0.879 | 0.879 | 1.210 |

could not have detected a hazard ratio below 1.210 (from the log-rank's own information, its variance 215.652 over the common cells; 80% power, α = 0.05)

**no significant difference (p = 0.879); could not have detected a hazard ratio below 1.210**

## Failures by kind

Each failed try's kind of failure, by the built-in rules; the same rules classified both runs. Counts, not a test: the verdict above is about all failures together.

| kind | A | A share | B | B share | change |
|---|---|---|---|---|---|
| unclassified_error | 601 | 58.1% | 597 | 57.7% | -0.4 points |
| step_limit | 2 | 0.2% | 4 | 0.4% | +0.2 points |
| all failures | 603 | 58.3% | 601 | 58.1% | -0.2 points |

of 1,034 tries of A and 1,034 of B; a try has one kind

Trace has no kind for the labels too_many_errors and unsolved, so their failed tries count as unclassified_error. To name a label's kind, add it to trace.toml under [taxonomy.labels], as too_many_errors = "KIND", where KIND is timeout, rate_limit, context_overflow, loop_detected, step_limit, guardrail_blocked, tool_error, retrieval_error, format_error, abstained, crash or wrong_answer.

Signals seen on tries, failed or not:

| signal | A | A share | B | B share |
|---|---|---|---|---|
| over_budget | 2 | 0.2% | 4 | 0.4% |

For the share of runs that fail, input by input, and the inputs that changed: poisson-trace fix-check A B --inputs all

## What this cannot say

- The step index is where the run stopped, not why. A run that died at a tool step may have gone wrong three steps earlier.
- Capped runs are censored at their last recorded step. If they would have died soon after, the curve is optimistic by that much. A run that timed out ends where it stopped, counted beside the kinds and not as a death; the header counts both.
- Excluded rows are not on the curve; the header counts them by reason.
- On one run, this is a description. Only a comparison of two stored runs on the same cells says whether anything moved, and only within what it could not have detected.

next: poisson-trace fix-check "tau2-airline 2026-09-17 b" "tau2-airline 2026-09-17 c" --store runs --event unsolved --event max_steps --event too_many_errors --inputs all
