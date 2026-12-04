#!/usr/bin/env bash
# The launch study's synthetic half, rerun from the stored runs: Trace's comparison and the
# re-run rule on the four pairs of the six main runs (small and large; A against A', the
# unchanged pair, and A against B, the planted change), the consistency measure on the large
# unchanged pair, and Trace's comparison on each of the 200 null pairs. Run from the
# repository root. Reads stored runs only; writes only under $OUT. Every exit code is kept;
# Trace's "too small to tell" is a verdict, not a failure, so nothing here stops on it.
#
# The comparisons use the arguments the study used on 2026-09-28 (study/scripts/run_study.sh
# and study/scripts/false_alarm.py); only the store paths differ.
#
#   OUT     the folder to write (default: out)
#   PY      a Python with poisson-prove and poisson-trace installed (default: python)
#   TRACE   the poisson-trace command (default: poisson-trace)
set -u
export PYTHONDONTWRITEBYTECODE=1
OUT=${OUT:-out}
PY=${PY:-python}
T=${TRACE:-poisson-trace}
S=scripts
RUNS=synthetic/runs
NULL=synthetic/null-pairs
D="$OUT/synthetic"
mkdir -p "$D"/{compare,naive}

id() { awk -v k="$1" '$1 == k { print $2 }' synthetic/run-ids.txt; }

pair() {  # pair NAME A B LABEL
  local name=$1 a=$2 b=$3 label=$4
  $T compare $a $b --store $RUNS --event wrong_state --by step --max-mde-hr 1.3 \
    --at 1 --at 2 --at 3 > $D/compare/$name.md; echo $? > $D/compare/$name.exit
  $T compare $a $b --store $RUNS --event wrong_state --by step --max-mde-hr 1.3 \
    --at 1 --at 2 --at 3 --json > $D/compare/$name.json
  $PY $S/naive.py $RUNS $a $b --event wrong_state --label "$label" > $D/naive/$name.json
  echo $? > $D/naive/$name.exit
}

pair small-A-vs-A2 "$(id small-A)" "$(id small-A2)" "small A vs A'"
pair small-A-vs-B "$(id small-A)" "$(id small-B)" "small A vs B"
pair large-A-vs-A2 "$(id large-A)" "$(id large-A2)" "large A vs A'"
pair large-A-vs-B "$(id large-A)" "$(id large-B)" "large A vs B"

# The synthetic control row: p, C and kappa on the large unchanged pair.
$PY $S/consistency.py --label "synthetic large A vs A'" --store $RUNS --a "$(id large-A)" \
  --candidate "$(id large-A2)" --event wrong_state --naive-json $D/naive/large-A-vs-A2.json \
  > $D/consistency.json; echo $? > $D/consistency.exit

# The 200 null pairs, in the order they were run.
$PY $S/null_pairs.py synthetic/null-pairs.jsonl $NULL "$T" $D/null-pairs.jsonl $D/null-pairs-summary.json
echo $? > $D/null-pairs.exit

echo done
