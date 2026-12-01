#!/usr/bin/env bash
# The real-data analysis's commands, in the pre-registered order, for the four real sets.
# Run from the repository root. Reads stored runs only; writes only under $OUT. Every exit
# code is kept; Trace's exit 2 ("too small to tell") is a verdict, not a failure, so nothing
# here stops on it.
#
#   RUNS    the store holding the tau2 T.4 run and the HumanEval pair (default: runs)
#   R1      the store holding the tau2 R.1 pair (default: public/same-run-twice/runs,
#           fetched by scripts/fetch_public.py)
#   CARD    the calibration card's episodes.jsonl (default: public/calibration/episodes.jsonl,
#           fetched by scripts/fetch_public.py)
#   OUT     the folder to write (default: out)
#   PY      a Python with poisson-prove and poisson-trace installed (default: python)
#   TRACE   the poisson-trace command (default: poisson-trace)
set -u
export PYTHONDONTWRITEBYTECODE=1
RUNS=${RUNS:-runs}
R1=${R1:-public/same-run-twice/runs}
CARD=${CARD:-public/calibration/episodes.jsonl}
OUT=${OUT:-out}
PY=${PY:-python}
T=${TRACE:-poisson-trace}
S=scripts
NAIVE="$S/naive.py"
mkdir -p "$OUT"/{tau2-r1,tau2-t4a,humaneval,calibration}

# --- Set 1: tau2-airline R.1 pair, two stored runs, same seeds ---------------------------
A=20260915T210140Z-4847; C=20260915T211148Z-965d; D="$OUT/tau2-r1"
$T compare $A $C --store "$R1" --event unsolved --max-mde-hr 1.3 --json > $D/compare.json; echo $? > $D/compare.exit
$T compare $A $C --store "$R1" --event unsolved --max-mde-hr 1.3 > $D/compare.md
$PY $NAIVE "$R1" $A $C --event unsolved --label "tau2 R.1: R vs R'" > $D/naive.json; echo $? > $D/naive.exit
$PY $S/consistency.py --label "tau2 R.1: R vs R'" --store "$R1" --a $A --candidate $C \
  --event unsolved --naive-json $D/naive.json > $D/consistency.json; echo $? > $D/consistency.exit

# --- Set 2: tau2-airline T.4 arm A, one stored run read as two halves ------------------------
B=20260917T142935Z-10b3; D="$OUT/tau2-t4a"
V=(--view t4a-reps00-21=$B:0:21:44 --view t4a-reps22-43=$B:22:43:44)
EV=(--event unsolved --event max_steps --event too_many_errors)
$PY $S/view.py "${V[@]}" cells "$RUNS" t4a-reps00-21 > $D/cells.txt
$PY $S/view.py "${V[@]}" trace compare t4a-reps00-21 t4a-reps22-43 --store "$RUNS" "${EV[@]}" --max-mde-hr 1.3 --json > $D/compare.json; echo $? > $D/compare.exit
$PY $S/view.py "${V[@]}" trace compare t4a-reps00-21 t4a-reps22-43 --store "$RUNS" "${EV[@]}" --max-mde-hr 1.3 > $D/compare.md
$PY $S/view.py "${V[@]}" naive "$RUNS" t4a-reps00-21 t4a-reps22-43 "${EV[@]}" --label "tau2 T.4 arm A: reps 0-21 vs 22-43" > $D/naive.json; echo $? > $D/naive.exit
$PY $S/consistency.py "${V[@]}" --label "tau2 T.4 arm A: reps 0-21 vs 22-43" --store "$RUNS" \
  --a t4a-reps00-21 --candidate t4a-reps22-43 "${EV[@]}" --naive-json $D/naive.json > $D/consistency.json; echo $? > $D/consistency.exit

# --- Set 3: golden pilot HumanEval A / A', two stored runs, same seeds --------------------
A=20260905T185407Z-0313; C=20260905T195009Z-18ac; D="$OUT/humaneval"
EV=(--event failed_assertion --event crashed)
$T compare $A $C --store "$RUNS" "${EV[@]}" --max-mde-hr 1.3 --json > $D/compare.json; echo $? > $D/compare.exit
$T compare $A $C --store "$RUNS" "${EV[@]}" --max-mde-hr 1.3 > $D/compare.md
$PY $NAIVE "$RUNS" $A $C "${EV[@]}" --label "golden pilot HumanEval: A vs A'" > $D/naive.json; echo $? > $D/naive.exit
$PY $S/consistency.py --label "golden pilot HumanEval: A vs A'" --store "$RUNS" --a $A --candidate $C \
  "${EV[@]}" --naive-json $D/naive.json --group-key temperature > $D/consistency.json; echo $? > $D/consistency.exit

# --- Set 4: Tasks calibration card v2, gpt-5-nano, one JSONL file read as two halves ---------
# No span trace, so no Trace verdict: naive rule and consistency only.
J="$CARD"; D="$OUT/calibration"
V=(--view "card-attempts0-1=jsonl:$J:0:1:5" --view "card-attempts2-4=jsonl:$J:2:4:5")
EV=(--event overshoot --event wrong_state --event collateral_mutation --event malformed_call)
$PY -c 'import hashlib, sys; print(hashlib.sha256(open(sys.argv[1], "rb").read()).hexdigest() + "  " + sys.argv[1])' "$J" > $D/source.sha256
$PY $S/view.py "${V[@]}" cells "$RUNS" card-attempts0-1 > $D/cells.txt
$PY $S/view.py "${V[@]}" naive "$RUNS" card-attempts0-1 card-attempts2-4 "${EV[@]}" --label "calibration card v2: attempts 0-1 vs 2-4" > $D/naive.json; echo $? > $D/naive.exit
$PY $S/consistency.py "${V[@]}" --label "calibration card v2: attempts 0-1 vs 2-4" --store "$RUNS" \
  --a card-attempts0-1 --candidate card-attempts2-4 "${EV[@]}" --naive-json $D/naive.json --group-key arm_id > $D/consistency.json; echo $? > $D/consistency.exit

echo done
