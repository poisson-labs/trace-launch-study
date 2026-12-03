different  the new version failed slightly more often

# Poisson Trace · fix check · golden-pilot 2026-09-05 a (old) and golden-pilot 2026-09-05 b (new)

## Summary

- Compared: old golden-pilot 2026-09-05 a against new golden-pilot 2026-09-05 b, on the same 328 inputs: 10,496 tries of each. A try counts as failed when it ended crashed or failed_assertion.
- Question: Did the new version fail more or less often than the old? You asked that the run be able to catch a 5-point drop in how often it fails.
- Answer: Slightly more failures, if tries of an input count as independent (here they are much alike). The new version failed 1,387 of 10,496 tries and the old 1,338 of 10,496 (0.47 more per 100 tries; the 5 points you set was for a drop, not a rise); 32 of the net 49 extra failures come from task_id HumanEval/129 at both settings.
- Next: Run both versions side by side on these inputs with your own harness, then run `poisson-trace fix-check` on the two new runs.

## Before you act on this

- They started 56 min apart. Trace can't tell whether they were run side by side, so anything else that changed between them (the provider, the model behind the API, the day) may be part of the difference, in either direction.
- Both runs name the same target (golden-pilot/gpt-4o-mini-2024-07-18@v0); Trace can't tell what differs between them, only what you tell it.
- These results fit anything from 0.04 to 0.93 more failures per 100 tries (ranges built this way hold the true difference about 95 times in 100, if tries are independent), which does not include a 5-point drop.
- Tries of the same input are counted as separate chances; here they are much alike (agreement 0.78, where 0 is no more alike than chance and 1 is identical), and if they are near copies the answer is more confident than it should be.
- If each input failed equally often under both versions, a gap at least this big, either way, would turn up about 4 times in 100 (counting tries as independent).
- A check of which inputs went up and which went down can't rule out chance on its own (p = 0.127 in the report), so the gap rests on task_id HumanEval/129 at both settings. Without task_id HumanEval/129 at both settings, the gap is 0.16 points (p = 0.47).
- The whole range is at most 0.93 points, under the 5 points you set (you set it for a drop; this is a rise), if tries of an input are independent.
- Before putting the difference down to the version, run both side by side.

## Runs

- old: golden-pilot 2026-09-05 a (20260905T185407Z-0313) · target: golden-pilot/gpt-4o-mini-2024-07-18@v0 · status: complete · started: 2026-09-05T18:54:08.373078Z · declared repeats: 32
- Prove's tally (old): rows 10,496 · with outcome 10,496 · no outcome 0 · timed out 0 · infra 0 · other 0
- new: golden-pilot 2026-09-05 b (20260905T195009Z-18ac) · target: golden-pilot/gpt-4o-mini-2024-07-18@v0 · status: complete · started: 2026-09-05T19:50:10.199374Z · declared repeats: 32
- Prove's tally (new): rows 10,496 · with outcome 10,496 · no outcome 0 · timed out 0 · infra 0 · other 0
- the two runs started 56 min apart
- events: crashed, failed_assertion
- inputs: every input either run carries · selected 328 · compared 328 · left out 0
- rows used: old 10,496 (timed out 0, no outcome 0) · new 10,496 (timed out 0, no outcome 0)
- inputs short of the declared repeats: old 0 · new 0
- inputs with mixed outcomes across their repeats: old 54 · new 48

## The two versions

The old version and the new on the same inputs.

| version | runs | failed | failure share | did not fail |
|---|---|---|---|---|
| old | 10,496 | 1,338 | 12.7% | 87.3% |
| new | 10,496 | 1,387 | 13.2% | 86.8% |

The old version did not fail on 87.3% of its episodes on these inputs.

## Failures by kind

Each failed try's kind of failure, by the built-in rules; the same rules classified both runs. Counts, not a test: the verdict above is about all failures together.

| kind | old | old share | new | new share | change |
|---|---|---|---|---|---|
| unclassified_error | 1,337 | 12.7% | 1,387 | 13.2% | +0.5 points |
| step_limit | 1 | 0.0% | 0 | 0.0% | -0.0 points |
| all failures | 1,338 | 12.7% | 1,387 | 13.2% | +0.5 points |

of 10,496 tries of the old version and 10,496 of the new; a try has one kind

Trace has no kind for the labels crashed and failed_assertion, so their failed tries count as unclassified_error. To name a label's kind, add it to trace.toml under [taxonomy.labels], as crashed = "KIND", where KIND is timeout, rate_limit, context_overflow, loop_detected, step_limit, guardrail_blocked, tool_error, retrieval_error, format_error, abstained, crash or wrong_answer.

Signals seen on tries, failed or not:

| signal | old | old share | new | new share |
|---|---|---|---|---|
| over_budget | 1 | 0.0% | 0 | 0.0% |

## The comparison

exact conditional Cochran-Mantel-Haenszel test, stratified by input over 328 inputs (58 informative), two-sided; α = 0.05.

new failures: observed 1,387, expected 1,362.500, variance 131.139; p = 0.036
difference: +0.47 points, new minus old (+0.04 to +0.93; Mantel-Haenszel weights; range: stratified Miettinen-Nurminen score interval, 95%, for these inputs as run)
by input: p = 0.127 (sign-flip over the 47 inputs that moved, 100,000 draws, seed = 0); not part of the line below

## Consistency

failure share 0.130 · fails again 0.808 · κ 0.779 · within-input variance 0.025 against pooled 0.113
a comparison that ignored the inputs would need 1/(1 − κ) = 4.52 times the runs

## What it could not have detected

proportional change on every input, 80% power, α = 0.05, continuity-corrected normal approximation to the stratified statistic.

- a drop in failure share: could not have detected one below 0.64 points
- a rise in failure share: could not have detected one below 0.66 points

**different: the new version failed more on these inputs (exact Cochran-Mantel-Haenszel, stratified by input, p = 0.036)**

## Inputs that changed

Fisher's exact test per input, Benjamini-Hochberg at q = 0.05 over 328 inputs; 2 flagged.

| input | old failed/runs | new failed/runs | change | p | q | flag |
|---|---|---|---|---|---|---|
| {"task_id":"HumanEval/129","temperature":0.7} | 12/32 | 32/32 | +62.5 points | 2.30e-08 | 7.55e-06 | failed more in new |
| {"task_id":"HumanEval/129","temperature":0.0} | 20/32 | 32/32 | +37.5 points | 1.38e-04 | 0.023 | failed more in new |
| {"task_id":"HumanEval/64","temperature":0.7} | 4/32 | 0/32 | -12.5 points | 0.113 | 1.000 | – |
| {"task_id":"HumanEval/91","temperature":0.7} | 28/32 | 32/32 | +12.5 points | 0.113 | 1.000 | – |
| {"task_id":"HumanEval/22","temperature":0.7} | 0/32 | 4/32 | +12.5 points | 0.113 | 1.000 | – |
| {"task_id":"HumanEval/75","temperature":0.7} | 19/32 | 12/32 | -21.9 points | 0.133 | 1.000 | – |
| {"task_id":"HumanEval/137","temperature":0.7} | 14/32 | 8/32 | -18.8 points | 0.188 | 1.000 | – |
| {"task_id":"HumanEval/83","temperature":0.0} | 27/32 | 31/32 | +12.5 points | 0.196 | 1.000 | – |
| {"task_id":"HumanEval/142","temperature":0.0} | 11/32 | 17/32 | +18.8 points | 0.207 | 1.000 | – |
| {"task_id":"HumanEval/32","temperature":0.7} | 23/32 | 28/32 | +15.6 points | 0.213 | 1.000 | – |

10 of 328 inputs shown, by ascending p; --json lists all.

A lone changed input is flagged only if its p is below α / M = 0.000152, and the smallest p an input of this design can give is 1.09e-18: a lone change can be flagged; a lone complete flip needs 9 repeats per arm. An input with no flag is not an input that did not change.

## What this cannot say

- A difference between two stored runs is a difference between the runs. The version, the provider and the hour changed together unless the two were run side by side, and this test cannot separate them.
- Repeat runs of one input are read as separate draws and never as replays: a served model is not bit-identical on repeat, so nothing here matches a run of the old version to a run of the new by seed.
- If repeat runs of one input are near copies of one another, the run-level test overstates its confidence. The by-input line does not depend on that.
- Rows with no outcome are left out of both arms and counted in the header. A new version that times out where the old one failed does not show as a failure here.
- Trace reads the runs it is given. If the inputs were chosen by the old arm's own outcomes, or the more favourable of several runs was handed over, the confidence printed does not hold.
- The detection limit and the run counts are computed from these runs' own failure rates, which are estimates. They are a guide to the next design, not a promise about it.

next: poisson-trace fix-check --help
