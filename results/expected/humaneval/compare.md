no significant difference  the gap could be chance

# Poisson Trace · compare · golden-pilot 2026-09-05 a (before) and golden-pilot 2026-09-05 b (after)

## Summary

- Compared: before golden-pilot 2026-09-05 a against after golden-pilot 2026-09-05 b, on the same 328 inputs: 10,496 tries each. A try counts as failed when it ended crashed or failed_assertion.
- Question: Step by step, among tries still going, did the after version fail more or less often? You asked to see that rate change 1.3-fold, either way.
- Answer: No clear change. 1,387 of 10,496 tries failed after and 1,338 of 10,496 before; by Trace's estimate these tries would catch a 1.27-fold change in that rate 4 times in 5, so a smaller change could be hiding; after against before, the per-step failure rate is 1.15 times as high (0.97 to 1.35).
- Next: Compare how often each version fails overall: `poisson-trace fix-check "golden-pilot 2026-09-05 a" "golden-pilot 2026-09-05 b" --store runs --event failed_assertion --event crashed --inputs all --max-mde X`, choosing X before you look.

## Before you act on this

- They started 56 min apart. Trace can't tell whether they were run side by side, so anything else that changed between them (the provider, the model behind the API, the day) may be part of the difference, in either direction.
- Both runs name the same target (golden-pilot/gpt-4o-mini-2024-07-18@v0); Trace can't tell what differs between them, only what you tell it.
- A try that finished without failing counts as still going up to its last step, so this mixes how often and how early tries fail. Tries of the same input are counted as separate chances; if they are near copies, this is more confident than it should be.
- A 1.27-fold change means the per-step failure rate among tries still going rises 1.27 times, or falls to 0.79 of what it was; it is not the ratio of the failure counts.
- This asks whether failures come sooner or later among tries still going. Whether a version fails more often overall is fix-check's question, and on the same two runs the two can read differently.

## Run A (before)

- run: golden-pilot 2026-09-05 a (20260905T185407Z-0313) · target: golden-pilot/gpt-4o-mini-2024-07-18@v0 · t_unit: tool_calls · status: complete · cap: 1,000 spans
- Prove's tally: rows 10,496 · with outcome 10,496 · no outcome 0 · timed out 0 · infra 0 · other 0
- placement: placed 10,496 · died 1,338 · ended 9,158 · timed out 0 · capped 0 · excluded 0
- events: crashed, failed_assertion

## Run B (after)

- run: golden-pilot 2026-09-05 b (20260905T195009Z-18ac) · target: golden-pilot/gpt-4o-mini-2024-07-18@v0 · t_unit: tool_calls · status: complete · cap: 1,000 spans
- Prove's tally: rows 10,496 · with outcome 10,496 · no outcome 0 · timed out 0 · infra 0 · other 0
- placement: placed 10,496 · died 1,387 · ended 9,109 · timed out 0 · capped 0 · excluded 0
- events: crashed, failed_assertion

## Comparison

log-rank, stratified by config cell over 328 common cells (excluded: 0 in A only, 0 in B only), unpaired, though the runs share a run_salt; α = 0.05.

| arm | placed | died | observed | expected |
|---|---|---|---|---|
| A (before) | 10,496 | 1,338 | 1,338 | 1,356.944 |
| B (after) | 10,496 | 1,387 | 1,387 | 1,368.056 |

statistic: χ² = 2.570 on 1 d.f., variance 139.635, p = 0.109
direction: runs die later in A (before) than in B (after): runs die earlier in B
hazard ratio, after against before: 1.15 (0.97 to 1.35, 95%); Peto's one-step estimate from the observed, expected and variance above

The test compares, step by step, the failure rate among tries still going; the rows by step below and the curves `poisson-trace where` draws give the share of tries failed by a step. A version whose tries finish sooner can differ in one and not the other.

### Per kind

cause-specific log-rank, stratified by config cell, deaths of other kinds censored at their step; Benjamini–Hochberg at q = 0.05.

| kind | deaths A | deaths B | χ² | p | q | could not have detected a hazard ratio below |
|---|---|---|---|---|---|---|
| llm | 8 | 11 | 0.459 | 0.498 | 0.498 | 4.603 |
| tool | 1,330 | 1,376 | 2.299 | 0.129 | 0.259 | 1.271 |

could not have detected a hazard ratio below 1.268 (from the log-rank's own information, its variance 139.635 over the common cells; 80% power, α = 0.05)

**no significant difference (p = 0.109); could not have detected a hazard ratio below 1.268**

## Failures by kind

Each failed try's kind of failure, by the built-in rules; the same rules classified both runs. Counts, not a test: the verdict above is about all failures together.

| kind | A | A share | B | B share | change |
|---|---|---|---|---|---|
| unclassified_error | 1,337 | 12.7% | 1,387 | 13.2% | +0.5 points |
| step_limit | 1 | 0.0% | 0 | 0.0% | -0.0 points |
| all failures | 1,338 | 12.7% | 1,387 | 13.2% | +0.5 points |

of 10,496 tries of A and 10,496 of B; a try has one kind

Trace has no kind for the labels crashed and failed_assertion, so their failed tries count as unclassified_error. To name a label's kind, add it to trace.toml under [taxonomy.labels], as crashed = "KIND", where KIND is timeout, rate_limit, context_overflow, loop_detected, step_limit, guardrail_blocked, tool_error, retrieval_error, format_error, abstained, crash or wrong_answer.

Signals seen on tries, failed or not:

| signal | A | A share | B | B share |
|---|---|---|---|---|
| over_budget | 1 | 0.0% | 0 | 0.0% |

For the share of runs that fail, input by input, and the inputs that changed: poisson-trace fix-check A B --inputs all

## What this cannot say

- The step index is where the run stopped, not why. A run that died at a tool step may have gone wrong three steps earlier.
- Capped runs are censored at their last recorded step. If they would have died soon after, the curve is optimistic by that much. A run that timed out ends where it stopped, counted beside the kinds and not as a death; the header counts both.
- Excluded rows are not on the curve; the header counts them by reason.
- On one run, this is a description. Only a comparison of two stored runs on the same cells says whether anything moved, and only within what it could not have detected.

next: poisson-trace fix-check "golden-pilot 2026-09-05 a" "golden-pilot 2026-09-05 b" --store runs --event failed_assertion --event crashed --inputs all
