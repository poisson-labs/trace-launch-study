too small to tell  too few failures to see a 1.3-fold change

# Poisson Trace · compare · tau2-airline 2026-09-15 a (before) and tau2-airline 2026-09-15 b (after)

## Summary

- Compared: before tau2-airline 2026-09-15 a against after tau2-airline 2026-09-15 b, on the same 50 inputs: 200 tries each. A try counts as failed when it ended unsolved.
- Question: Step by step, among tries still going, did the after version fail more or less often? You asked to see that rate change 1.3-fold, either way.
- Answer: Can't tell yet. 112 of 200 tries failed after and 110 of 200 before; by Trace's estimate these tries would catch a 1.60-fold change in that rate 4 times in 5, and you asked about 1.3-fold; after against before, the per-step failure rate is 1.11 times as high (0.80 to 1.55).
- Next: Run each version 11 times on each of these 50 inputs with your own harness, then run `poisson-trace compare` on the two new runs.

## Before you act on this

- They started 10 min apart. Trace can't tell whether they were run side by side, so anything else that changed between them (the provider, the model behind the API, the day) may be part of the difference, in either direction.
- Both runs name the same target (tau2-airline/gpt-4.1-mini-2025-04-14@v0); Trace can't tell what differs between them, only what you tell it.
- A try that finished without failing counts as still going up to its last step, so this mixes how often and how early tries fail. Tries of the same input are counted as separate chances; if they are near copies, this is more confident than it should be.
- A 1.60-fold change means the per-step failure rate among tries still going rises 1.60 times, or falls to 0.62 of what it was; it is not the ratio of the failure counts.
- This asks whether failures come sooner or later among tries still going. Whether a version fails more often overall is fix-check's question, and on the same two runs the two can read differently.
- The 11 times per input is an estimate from these runs' failure rates. Even with good estimates, about half of runs built to it end up a little too small. Make it a fresh run, judged on its own.
- If a 1.60-fold change is the smallest that matters to you, and you would have said so before seeing this, `--max-mde-hr 1.604` accepts this design as it stands. That changes the label only, not the evidence.

## Run A (before)

- run: tau2-airline 2026-09-15 a (20260915T210140Z-4847) · target: tau2-airline/gpt-4.1-mini-2025-04-14@v0 · t_unit: steps · status: complete · cap: 200 spans
- Prove's tally: rows 200 · with outcome 200 · no outcome 0 · timed out 0 · infra 0 · other 0
- placement: placed 200 · died 110 · ended 90 · timed out 0 · capped 0 · excluded 0
- events: unsolved

## Run B (after)

- run: tau2-airline 2026-09-15 b (20260915T211148Z-965d) · target: tau2-airline/gpt-4.1-mini-2025-04-14@v0 · t_unit: steps · status: complete · cap: 200 spans
- Prove's tally: rows 200 · with outcome 200 · no outcome 0 · timed out 0 · infra 0 · other 0
- placement: placed 200 · died 112 · ended 88 · timed out 0 · capped 0 · excluded 0
- events: unsolved

## Comparison

log-rank, stratified by config cell over 50 common cells (excluded: 0 in A only, 0 in B only), unpaired, though the runs share a run_salt; α = 0.05.

| arm | placed | died | observed | expected |
|---|---|---|---|---|
| A (before) | 200 | 110 | 110 | 113.805 |
| B (after) | 200 | 112 | 112 | 108.195 |

statistic: χ² = 0.411 on 1 d.f., variance 35.223, p = 0.521
direction: runs die later in A (before) than in B (after): runs die earlier in B
hazard ratio, after against before: 1.11 (0.80 to 1.55, 95%); Peto's one-step estimate from the observed, expected and variance above

The test compares, step by step, the failure rate among tries still going; the rows by step below and the curves `poisson-trace where` draws give the share of tries failed by a step. A version whose tries finish sooner can differ in one and not the other.

### Per kind

cause-specific log-rank, stratified by config cell, deaths of other kinds censored at their step; Benjamini–Hochberg at q = 0.05.

| kind | deaths A | deaths B | χ² | p | q | could not have detected a hazard ratio below |
|---|---|---|---|---|---|---|
| llm | 110 | 112 | 0.411 | 0.521 | 0.521 | 1.603 |

could not have detected a hazard ratio below 1.603 (from the log-rank's own information, its variance 35.223 over the common cells; 80% power, α = 0.05)

**too small to tell: could not have detected a hazard ratio below 1.603, and 1.3 was asked for**

## Failures by kind

Each failed try's kind of failure, by the built-in rules; the same rules classified both runs. Counts, not a test: the verdict above is about all failures together.

| kind | A | A share | B | B share | change |
|---|---|---|---|---|---|
| unclassified_error | 110 | 55.0% | 112 | 56.0% | +1.0 points |
| all failures | 110 | 55.0% | 112 | 56.0% | +1.0 points |

of 200 tries of A and 200 of B; a try has one kind

Trace has no kind for the label unsolved, so its failed tries count as unclassified_error. To name a label's kind, add it to trace.toml under [taxonomy.labels], as unsolved = "KIND", where KIND is timeout, rate_limit, context_overflow, loop_detected, step_limit, guardrail_blocked, tool_error, retrieval_error, format_error, abstained, crash or wrong_answer.

## Guidance

- tries: 11 per input per version on these 50 inputs would bring the detectable hazard ratio to 1.3: the log-rank's expected information there, 114.5, reaches the 114.0 that 1.3 needs; this design has 4
- ceiling: --max-mde-hr 1.604 accepts this design as it stands

These numbers assume each input fails and finishes, step by step, at the rates these two runs show (no change between the versions), and that the next runs are on the same inputs. It is a guide to the next design and not a promise about it: a design built to the number has an expected limit at the ceiling asked for, so about half the time its own limit will land a little above.

For the share of runs that fail, input by input, and the inputs that changed: poisson-trace fix-check A B --inputs all

## What this cannot say

- The step index is where the run stopped, not why. A run that died at a tool step may have gone wrong three steps earlier.
- Capped runs are censored at their last recorded step. If they would have died soon after, the curve is optimistic by that much. A run that timed out ends where it stopped, counted beside the kinds and not as a death; the header counts both.
- Excluded rows are not on the curve; the header counts them by reason.
- On one run, this is a description. Only a comparison of two stored runs on the same cells says whether anything moved, and only within what it could not have detected.

next: poisson-trace fix-check "tau2-airline 2026-09-15 a" "tau2-airline 2026-09-15 b" --store public/same-run-twice/runs --event unsolved --inputs all
