<!--
Published copy of the launch study's pre-registration, written and committed on 2026-09-28
before any run of the study. The text is unchanged except for the edits listed here.
-->

# About this copy

This is the pre-registration of the synthetic launch study, as it was committed before any run
(sha256 of the filed file: `07d094a26695f6af2b2c5b1dd49a1196da51fc8335249ff4d9171ed25c18c1df`). The study's own files are in
`study/`, byte for byte as they were run, and its stores are in `synthetic/` (the six main runs
in `synthetic/runs/`, the null pairs' runs in `synthetic/null-pairs/`). Of its `evidence/`, the
two files a rerun needs are in `synthetic/`: the run ids (`run-ids.txt`) and the list of null
pairs (`null-pairs.jsonl`, filed as `false-alarm-pairs.jsonl`). The real-data pre-registration
(`PREREGISTRATION-REAL-DATA.md`) is an addendum to this one and refers to its sections. Its §13 says "None": the real-data addendum was kept in a separate file so that this
one stayed unchanged.

Edits made for publication, 12 in all, none to a definition, threshold, count, result or date:

- Opening note: who wrote it and links to internal notes, replaced with a plain list of the sources read.
- §1: an internal name for Trace's first build, replaced by "Trace's first build".
- §2, the Poisson Trace row: the same internal name.
- §2, the Python row: a local path, replaced by "the study's own virtual environment".
- §2, the arm row: the name of an earlier demo, replaced by a description.
- §3: a phrase naming who wrote this document, replaced by "the author of this document".
- §2, the Poisson Tasks row: the same earlier demo's name, replaced by a description.
- §3: the same earlier demo's name, replaced by a description.
- §6.3: two local paths and a phrase naming who ran the study, replaced by descriptions.
- §8: a local path, replaced by a description.
- §9: the internal name for Trace's first build.
- The closing line of links to internal notes, removed.
- The front matter (title, type, status, date, the commits read, tags) is removed.

---

# Trace Launch Study: pre-registration

> **Written** on 2026-09-28, for the study that went out with Poisson Trace on 2026-10-01 beside
> the Poisson Labs response to LangSmith Engine v2. Sources, all read only: the specification
> of Trace's first comparison, Trace's first build (the README example, the tau2 null pair,
> the chart style), an earlier pre-registered demo (the discipline copied here), the Engine v2
> post (LangChain, *LangSmith Engine v2: Red teaming and automated testing*, Ben Tannyhill and
> Trammell Saltzgaber, 2026-09-24, https://www.langchain.com/blog/langsmith-engine-v2-redteam,
> fetched 2026-09-28), and the lab's standing rules for studies.
>
> **Nothing here is edited after a run.** A change is a dated addendum under §12, and each
> addendum says why it still precedes the data it governs. The four locked files of §3 and §5
> are fixed by sha256; the two registries refuse to import when their rates file hashes to
> anything else.
>
> **Spend: $0.00.** No paid call, no model, no network beyond PyPI for the venv. Everything
> runs on this laptop on Tasks' scripted path.

---

## 0. What this fixes

1. The workload and what in it is Tasks' and what is the study's (§2).
2. The three arms, the planted change, and the sealed stage (§3).
3. The pilot that fixed the rates and the speed (§4).
4. The seeds policy, the cells, and which run counts (§5).
5. Both sizes and the exact Prove and Trace commands (§6).
6. The naive method, defined so it can be computed by anyone (§7).
7. The false-alarm check and its scoring rule (§8).
8. The real data point (§9).
9. The predictions, each with the probability the simulation gives it, and what counts as a
   miss (§10).
10. What the study cannot show (§11), the digests (§12), addenda (§13).

**What is sealed.** The name of the stage whose failure rate version B doubles appears in one
place only: `study/trace_launch_study/sealed_b.toml`. This document and everything under
`evidence/` carry that file's digest and never its contents. The file is opened after all four
comparisons of §6 and the 200 pairs of §8 have been run and their verdicts written down (§10.3).

---

## 1. The question, stated so it can fail

Engine v2 says it validates a proposed fix by reproducing the failure ("running the offending
inputs against your agent"), then "testing it against the same inputs" and adjusting until
"Engine confirms the fix resolves the issue". No sample size, confidence level or test is
stated, and nothing is said about a stochastic agent. This study runs that method and Trace's
comparison on the same stored runs and reports what each concludes, on:

- **A vs A'**: the same scripted agent twice, nothing changed, fresh randomness.
- **A vs B**: the same agent with one planted change that raises the hazard of dying at one
  stage of the workflow.

at a **small** size that is honestly underpowered for the planted change and a **large** size
that is well powered, plus 200 more no-change pairs at the large size for the false-alarm rate,
plus the one real null pair Trace's first build already compared.

Every figure in the synthetic part is **synthetic, planted by construction**. This is a
demonstration of method on a scripted workload, not a claim about production agents.

---

## 2. The workload

| | |
|---|---|
| Poisson Tasks | main at `232b61b8badd08c1e03456d8a002964c81788612`, read only; installed into the study venv from the checkout (`uv pip install <checkout>`), with the o200k_base encoding file copied from the checkout (sha256 `446a9538…bfb1a2d`, the digest Tasks pins). `tasks.py` sha256 `edfbf1a27d18cd529557cd5895097fa927a9b01fcc03ba588258cbee2d4acada`; generator hash `9008bbf9a0030afccd250dd0102182916625fef12679829938ace641802ddad6`, the same as the earlier demo's at `89470a4`. |
| Prove | main at `98dc6af0e8b66f733c98d3867035e21bba5c219d` (`proofload.__version__ == "0.0.1"`), read only, same install. Local backend only. |
| Poisson Trace | main at `6d573970bcee7cc527377e30ad878c848f90c50a` (0.1.0, the merge of its first build), read only, same install. |
| Python and platform | 3.12.13, macOS 26.3 arm64; the study's own virtual environment; the full freeze in `evidence/environment-freeze.txt`. |
| The arm | Tasks' `depth:d3`, strict, split `eval`, generator `tg-m3-v1`, slack 4, horizon 8: the swept arm of an earlier pre-registered demo. Every d3 chain is exactly three required calls, in this order: `submit_review_<domain>`, `submit_sample_<domain>`, `submit_measure_<domain>` (checked on seeds 0–39 and on the 50 task seeds of §5). The three **stages** are `review`, `sample`, `measure`. |
| Outcomes | Tasks' strict label: `passed`, or `wrong_state` when a call was made wrongly and the record did not reach its goal. The event is **`wrong_state`**. |

### 2.1 The study's policy, and why Tasks' `faulty` policy is not used

Tasks' scripted `faulty` policy fails every required call at one rate keyed on the task seed
alone (`adapter.py`, "`faulty`'s draws are keyed on the seed, the plant and the step, and on
nothing else"). So the same task, re-run, fails the same way every time. A re-run study needs the
opposite: the same task re-run with fresh agent randomness. And Tasks' scripted target returns
an `Episode` with no span trace, so Trace would place nothing.

The study therefore carries its own policy, `study/trace_launch_study/policy.py`, on Tasks'
engine. What is whose, exactly:

- **Tasks'**, imported and unchanged: the generator (`generate`), the scenario and engine
  (`scenario_for`, `init_state`, `apply`), the `Run` record, the outcome map (`to_episode`, the
  strict judgement), the cfg contract (`_check_cfg`, `_check_generator_hash`), the corrupted
  call (`_botch`), the closing reply (`_REPLY`) and the scripted format spec (`_DIRECT`). The
  five underscored names are imported rather than paraphrased so the study runs the adapter's
  own rule.
- **The study's**: which call fails. Each of the three calls fails independently at the rate of
  its stage, by a keyed hash of Prove's per-episode seed, the stage and the step
  (`draw(seed, stage, step)`, 53 bits, domain `trace-launch-study/draw/1`). A failed call is
  made wrongly (`_botch`), the engine rejects it, and the policy replies, as `faulty` does.
- **The trace**: one `tool` span per sampled call, `step_name` the stage, `name` the tool,
  real wall-clock `start_ns`/`end_ns` around the engine call, span ids `s1`, `s2`, `s3` so ties
  order by step. The closing reply is not a step. A run that fails at step k has k spans, the
  k-th carrying the engine's rejection as `error`. The envelope goes in `meta["trace"]` as
  `proofload.trace/1` (`source = "record"`, `source_version = "trace-launch-study/1"`); Prove
  stores it as it stores any rollout's own trace, with no `[capture]` table.

So on Trace's clock a run dies at step 1, 2 or 3, of cause `review`, `sample` or `measure`
under `--by step`, or is censored at step 3 when all three calls succeed. The kind of every
span is `tool`, so `--by kind` would show one cause; the study reports `--by step`.

### 2.2 The rates

| | review | sample | measure | Episode failure, 1 − Π(1 − p) |
|---|---|---|---|---|
| Version A (and A') | 0.10 | 0.10 | 0.10 | 27.1% |
| Version B | one stage at **0.20**, the other two at 0.10 | | | 35.2% |

Version B doubles one stage's per-call failure rate. In hazard terms that stage's discrete
hazard doubles and the other two are unchanged, so the change is not proportional over steps;
the log-rank remains a valid test of equal survival (exact under the null, less than fully
efficient under this alternative), and its implied hazard ratio, simulated in §10, is about
1.3 to 1.46 depending on which stage is doubled.

---

## 3. The arms and the sealed stage

| Arm | Target | Rates file | Digest-locked by |
|---|---|---|---|
| A | `trace_launch_study.registry_a:version_a` | `rates_a.toml` | `registry_a.py` |
| A' | the same target again, a fresh run | `rates_a.toml` | |
| B | `trace_launch_study.registry_b:version_b` | `sealed_b.toml` (**sealed**) | `registry_b.py` |

**How the stage was chosen.** Drawn once, uniformly from the three, by the operating system's
random source (`secrets.SystemRandom().choice`) on 2026-09-28 by
`study/scripts/write_sealed.py`, which wrote it straight into `sealed_b.toml` and printed only
digests and structural checks (`evidence/write_sealed-output.txt`: "exactly one stage of B at
0.20"). The script refuses to overwrite an existing file, so it cannot re-draw in place. The
author of this document has not read the file.

**What "sealed" means here, plainly** (as in the earlier demo's pre-registration): a lock and a rule,
not a secret from the machinery. The lock: `registry_b.py` refuses to import unless the file
hashes to §12's digest, and §10.3 checks the digest again before the file is opened. The rule:
the name is not shown or said until §10.3. Prove reads the file on every version B episode.
One consequence is disclosed rather than hidden: predicted power differs slightly with the
stage's position (a stage-1 death has the largest at-risk set), so `evidence/predictions.json`,
computed from the sealed file by a script that prints no name, differs by a few points from the
three hypothetical rows of `evidence/predictions-by-stage.md`. A reader who ran the simulation
for each stage could infer the drawn one from that. The seal's job is to prove the choice was
fixed before any run, which the digest and this commit do; it is not a cryptographic secret.

---

## 4. The pilot: free, on the laptop

Before any locked file existed, the policy was run through Prove on five throwaway tasks (11,
22, 33, 44, 55) at 200 replicates, every stage at 0.10, twice (`evidence/pilot/`):

| run | rows | wrong_state | deaths at step 1 / 2 / 3 |
|---|---|---|---|
| `20260928T194631Z-d9e5` | 1000 | 282 (28.2%) | 106 / 77 / 99 |
| `20260928T194634Z-dc25` | 1000 | 254 (25.4%) | 98 / 79 / 77 |

Exact expectation 27.1% with 27.1 · 8.1 · 10.0 deaths per 100 at steps 1 / 2 / 3 (10.0 / 9.0 /
8.1 per 100 episodes). Both runs sit within ordinary sampling error of it (standard error 1.4
points per run). Prove stored every row with its trace; Trace placed all 1000 rows of each run
(placed 1000, excluded 0), read the three stages as causes, and compared the pair in 0.70 s
(`evidence/pilot/pilot-compare.md`: p = 0.179, *no significant difference*, minimum detectable
hazard ratio 1.274). The naive method on the pilot pair (`evidence/pilot/naive-pilot.json`):
219 of 282 failing inputs "fixed" on one re-run of the unchanged agent (77.7%).

**Speed:** 2.8 ms per episode under Prove, 1.4 ms calling the target directly. The gate check
at N = 4 refused with MDE 0.5000 and stored nothing.

---

## 5. The seeds policy, the cells, and which run counts

**The cells are tasks.** The sweep's `task` axis holds 50 task seeds, drawn once, uniformly
from 1 to 2³¹ − 1, by `secrets.SystemRandom().sample` in the same script, and listed in both
sweep files (they are not secret). Each cell is one task; `config_hash` is Prove's hash of the
cell's config, so Trace's stratification by cell is stratification by task, as on the tau2 pair
(50 tasks × 4 replicates). The other four axes are single values the target checks: `slack 4`,
`horizon 8`, `strictness "strict"`, the generator hash.

**The seeds.** Prove derives each episode's seed as the first four bytes of
`sha256("<run_salt>:<config_hash>:<replicate_index>")`. That seed drives the agent's draws only
(§2.1); the task is fixed by the cell. **Every run takes a fresh salt that Prove draws**
(`os.urandom(8)`): no `--salt`, no `--pair-with`, for any arm at any size. So A' and B are
independent re-runs of the same 50 tasks, and no salt can be chosen by anyone. This is the one
seeds policy for the whole study, the false-alarm pairs included.

**Which run counts.** At each size, the first complete run of each arm, started in the order
A, A', B, is the pre-registered one. Every run started is listed in the report with its run id
and whether it completed. A refused or errored run is reported and replaced by the next one in
the same order; a later complete run is a replication and is reported beside the first, never in
its place. Nothing is re-run because of what it showed.

---

## 6. The two sizes, exactly

### 6.1 Sizes

| | Small | Large |
|---|---|---|
| Runs per task per arm | **2** | **40** |
| Episodes per arm | 100 | 2,000 |
| Episodes over the three arms | 300 | 6,000 |
| Prove's gate | refuses at MDE 0.5000; accepted with `--max-mde 0.5` | refuses at MDE 0.2949; accepted with `--max-mde 0.295` |

Both refusals were produced on 2026-09-28 by Prove's own `check_power` on the locked sweep
files, storing nothing (`evidence/runs/gate-small.txt`, `gate-large.txt` are the refusals as the
study run records them). The small size is Prove's smallest design (N = 2) on the same 50
tasks; it is chosen to be underpowered for the planted change, and §10 says by how much.

### 6.2 The sweep files

`study/sweeps/small.toml` and `study/sweeps/large.toml`, locked by §12's digests: `target_id =
"tasks-trace-launch-study@v1"`, `t_unit = "turns"`, the five axes of §5 in the order `task`,
`slack`, `horizon`, `strictness`, `generator_hash`; they differ only in `replicates`. No
`[capture]`, `[chaos]` or `[declare]` table.

### 6.3 The commands

All from the study's working folder in its venv, with `PYTHONPATH` pointing at
`study/` beside this document, `STUDY_STORE` the study's store folder. Every
run passes `--yes` (the run is unattended; Prove's pre-flight block is kept in
`evidence/runs/`) and `--batch-size 500` (the store's part size; nothing statistical). The
script `study/scripts/run_study.sh` runs exactly these, in this order, and keeps every output:

```
proofload --store $STUDY_STORE sweep study/sweeps/small.toml --target trace_launch_study.registry_a:version_a --yes --max-mde 0.5   --batch-size 500   # small A
proofload --store $STUDY_STORE sweep study/sweeps/small.toml --target trace_launch_study.registry_a:version_a --yes --max-mde 0.5   --batch-size 500   # small A'
proofload --store $STUDY_STORE sweep study/sweeps/small.toml --target trace_launch_study.registry_b:version_b --yes --max-mde 0.5   --batch-size 500   # small B
proofload --store $STUDY_STORE sweep study/sweeps/large.toml --target trace_launch_study.registry_a:version_a --yes --max-mde 0.295 --batch-size 500   # large A
proofload --store $STUDY_STORE sweep study/sweeps/large.toml --target trace_launch_study.registry_a:version_a --yes --max-mde 0.295 --batch-size 500   # large A'
proofload --store $STUDY_STORE sweep study/sweeps/large.toml --target trace_launch_study.registry_b:version_b --yes --max-mde 0.295 --batch-size 500   # large B

poisson-trace compare <A> <A'> --store $STUDY_STORE --event wrong_state --by step --max-mde-hr 1.3 --at 1 --at 2 --at 3      # and --json; at each size
poisson-trace compare <A> <B>  --store $STUDY_STORE --event wrong_state --by step --max-mde-hr 1.3 --at 1 --at 2 --at 3      # and --json; at each size
poisson-trace where   <run>    --store $STUDY_STORE --event wrong_state --by step --at 1 --at 2 --at 3 --json                 # each of the six runs
python study/scripts/naive.py $STUDY_STORE <A> <candidate> --event wrong_state                                                # the four pairs
```

**Trace's settings, fixed:** event `wrong_state`; `--by step`; `--alpha` at its default 0.05;
`--max-mde-hr 1.3`, the ceiling the Trace README's own example asks for and a hazard ratio
below the planted change's implied one (§2.2, §10), so the large sizes can clear it and the
small ones cannot; the three `--at` rows for the chart. The first `compare` at each size that
prints a verdict is the one reported; its exit code is kept.

---

## 7. The naive method, defined

"Re-run validation", as the Engine v2 post describes it and as it would be done on these stored
runs: the failing inputs of the baseline are re-run against the candidate, and the fix is
confirmed when they stop failing.

- **An input** is a (task, replicate index) pair: one cell and one replicate slot. The
  candidate run holds one fresh episode of that task at the same slot, drawn under a fresh salt
  (§5), which is exactly "the same input, run again".
- **The failing inputs** F are the baseline's rows with outcome `wrong_state`.
- **Fixed on one re-run:** the candidate's row at the same (task, replicate) is not
  `wrong_state`. The share is |fixed| / |F|, with a Wilson 95% interval.
- **Fixed within three re-runs:** any of the candidate's rows at replicate indices j, j+1, j+2
  (mod R) of that task is not `wrong_state`, the way an engine that keeps testing "until the
  fix resolves the issue" would count it. Same share and interval.
- It is computed by `study/scripts/naive.py` on the same four pairs Trace compares, from the same
  stored rows. It uses no test, states no confidence, and that is the point: it is the method as
  described, not a strawman with something removed.

The naive method's "verdict" is the share itself. Under no change at all, its expected value on
one re-run is 1 − 0.271 = **72.9%** (98.0% within three); on B, which is worse than A, it is
1 − 0.352 = **64.8%** (95.6% within three). Both are reported beside Trace's verdict on the same
pair.

---

## 8. The false-alarm check

**200 independent A vs A' pairs at the large size**, run by `study/scripts/false_alarm.py`
after the six runs of §6 and into a separate store
(`store-fa` in the study's working folder): for each pair, two fresh runs of version A
on `large.toml` (fresh salts, `--max-mde 0.295 --batch-size 500 --yes`), then `poisson-trace
compare … --event wrong_state --by step --max-mde-hr 1.3 --json`. One JSON line per pair, in
the order run; the main large A vs A' pair of §6 is not among them.

- **The statistic:** the number of pairs whose verdict is *different* (p < 0.05), over 200.
- **Expected:** 10 of 200, the nominal 5% (the log-rank is exact under the null up to its
  chi-square approximation; simulation gives 4.6% to 5.0% at this size, §10).
- **Reported:** the observed rate with its Wilson 95% interval; the p-value histogram; the
  count of *too small to tell* (expected 0: the minimum detectable hazard ratio at this size is
  1.181 to 1.189 over simulated designs, all under 1.3); the per-stage q-values' false-alarm
  rate as a side count.
- **Scoring rule:** the check passes when the Wilson 95% interval of the observed rate contains
  0.05. 800,000 episodes at 2.8 ms is about 40 minutes.

---

## 9. The real data point

The tau2-airline null pair of Trace's first build: `20260915T210140Z-4847` (A) and
`20260915T211148Z-965d` (B), `tau2-airline/gpt-4.1-mini-2025-04-14@v0`, the same agent twice,
50 tasks × 4 replicates, same seeds, ten minutes apart, stored on 2026-09-15, committed as
Trace's fixtures (`tests/fixtures/tau2`, manifests sha256 `cb190d29…` and `1d1c05d1…`). It is
not run again; it is re-read with today's install (`evidence/tau2/`): placed 200 / 200, died
110 / 112, 50 common cells, O_A 110, E_A 113.805, variance 35.223, χ² 0.411, p = 0.521,
minimum detectable hazard ratio 1.457, **too small to tell** at `--max-mde-hr 1.3` (exit 2).
Its event is `unsolved` and its clock is model calls (every span an `llm` root), so it is
shown beside the synthetic study, never pooled with it.

---

## 10. Predictions

Simulated under the study's own model by `study/scripts/predict.py` with Trace's own
`logrank_stratified` and `mde_hazard_ratio` imported from the installed package: 1,000 designs
per row from the sealed file (`evidence/predictions.json`, seed 0), and 500 per row for each
hypothetical stage (`evidence/predictions-by-stage.md`). "Detection limit" is Trace's minimum
detectable hazard ratio (Schoenfeld, 80% power, α = 0.05), printed by `compare`.

### 10.1 Trace's predicted detection limit, per pair

| Pair | Expected deaths (both arms) | Predicted detection limit (median, 5th–95th pct) |
|---|---|---|
| small A vs A' | 54.5 | **2.13** (2.00 – 2.31) |
| small A vs B | 62.2 | **2.04** (1.93 – 2.16) |
| large A vs A' | 1,085 | **1.185** (1.181 – 1.189) |
| large A vs B | 1,246 | **1.172** (1.168 – 1.176) |

### 10.2 The predictions, each with its simulated probability

1. **Both small pairs come out "too small to tell"** (exit 2). Simulated: A vs A' 95.6%; A vs
   B 69.3% from the sealed file (73% to 83% over the three possible stages). The other outcome
   for A vs B is *different*, a lucky detection at 17% to 27% power; the report keeps whichever
   comes out. Neither small pair can print *no significant difference* (0.0% simulated: the
   detection limit never reaches 1.3 at this size).
2. **The large A vs B is detected:** *different*, p < 0.05, exit 0. Simulated 100% (99.6% to
   100%). Direction: runs die earlier in B.
3. **The large A vs A' is "no significant difference"** with a detection limit (about 1.185)
   tighter than the planted change (implied hazard ratio about 1.3 to 1.46; the stage's hazard
   doubled). Simulated 95.4%; the other outcome is a false alarm at about 4.6%, which the report
   keeps and which §8 measures properly.
4. **The naive method reports a meaningful share of "fixed" failures on A' where nothing
   changed:** about 72.9% on one re-run and about 98% within three, on both sizes (the small
   pair has about 27 failing inputs, so its interval is wide). On B, which is worse, about
   64.8% and 95.6%.
5. **The false-alarm rate sits within its interval of the nominal level:** the Wilson 95%
   interval of (pairs called *different*) / 200 contains 0.05; expected 10 of 200; zero pairs
   *too small to tell*.
6. **Secondary, on the seal:** in the large A vs B per-step table, the stage with the smallest
   q is the sealed stage, and it is the only stage with q < 0.05. Scored at §10.3.

**A miss is a finding.** If any prediction misses, the report says so plainly, keeps the result,
and nothing is re-run. Side findings are logged, not chased.

### 10.3 Opening the seal

In this order, after every run of §6 and §8 has been compared and the verdicts written into
`evidence/`: (1) the four verdicts and the per-step tables are written down; (2) `shasum -a 256
study/trace_launch_study/sealed_b.toml` must print §12's digest, or the study's version B result
is void and that is the report; (3) the file is opened and the stage read off it as the one
whose rate differs from `rates_a.toml`; (4) prediction 6 is scored.

---

## 11. What this study cannot show

- **Anything about a real agent.** There is no model and no network; the noise is the planted
  draws. The one real pair (§9) is a null pair and shows only what Trace says on 400 real
  episodes.
- **A realistic effect shape.** The base rate is the same at every stage and in every task, and
  the change is exactly a doubling at exactly one stage.
- **Engine v2 itself.** The naive method is the post's description of re-run validation
  computed on stored runs; Engine's actual loop, its number of re-runs and any judgement it
  applies are not public. §7 states the rule used.
- **The paired test's gain.** The tasks are shared across arms and Trace's first slice does not
  use that (its test is unpaired, and it says so).
- **Prove's own cell-level verdicts.** The study reads Trace's comparison; Prove's `diff` on the
  same runs is not part of the design and is not reported as a result.

---

## 12. The digests

sha256 of each locked file's bytes, as committed with this document:

| File (under `study/`) | sha256 |
|---|---|
| `trace_launch_study/rates_a.toml` | `10d5a391069e51fa2be57181bf87ef6fb41f295f96280170d78f751899248e8f` |
| `trace_launch_study/sealed_b.toml` (**sealed**) | `a83ebe9cd0c3fa6b7c7e5c7e22d2dc660c93b1b72ac0e33278f093b84fb4d691` |
| `sweeps/small.toml` | `3a03781dea4ceaa7daba83858eb11b067659d6cf85a053716c938673ef0778ec` |
| `sweeps/large.toml` | `298c1ebaa5703d3fbfb57c1a0e6d1a7c6de882178b76573486bac1959c69aa85` |

`registry_a.py` carries the first digest and `registry_b.py` the second, and each refuses to
import otherwise. The digests of `policy.py`, the scripts and this document, as committed, are
in `evidence/digests.txt`; a document cannot hold its own hash.

---

## 13. Addenda

None.

