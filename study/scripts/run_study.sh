#!/bin/zsh
# The Trace Launch Study's main runs, in the pre-registered order. Run from a checkout of the
# study folder with the venv described in the pre-registration. Every command's output is
# kept under evidence/. Stops on the first failure.
set -e
STUDY="${0:A:h:h}"            # the study folder (scripts/..)
EVID="$STUDY/../evidence"
STORE="${STUDY_STORE:?set STUDY_STORE to the Prove store directory}"
export PYTHONPATH="$STUDY"
PL="${PROOFLOAD:?set PROOFLOAD to the proofload executable}"
PT="${POISSON_TRACE:?set POISSON_TRACE to the poisson-trace executable}"
A_TARGET="trace_launch_study.registry_a:version_a"
B_TARGET="trace_launch_study.registry_b:version_b"
mkdir -p "$EVID/runs" "$EVID/compare" "$EVID/naive"

run() {  # run NAME SWEEP TARGET MAX_MDE  -> prints the run id, keeps the pre-flight and summary
  local name=$1 spec=$2 target=$3 max_mde=$4
  "$PL" --store "$STORE" sweep "$spec" --target "$target" --yes --max-mde "$max_mde" \
    --batch-size 500 > "$EVID/runs/$name.txt" 2>&1
  grep '^run_id: ' "$EVID/runs/$name.txt" | tail -1 | sed 's/^run_id: //'
}

# 1. the gate's refusals, shown as Prove prints them (exit 2, nothing stored)
for size in small large; do
  set +e
  "$PL" --store "$STORE" sweep "$STUDY/sweeps/$size.toml" --target "$A_TARGET" --yes \
    > "$EVID/runs/gate-$size.txt" 2>&1
  echo "exit $?" >> "$EVID/runs/gate-$size.txt"
  set -e
done

# 2. the six runs, in this order: small A, A', B; large A, A', B
typeset -A RUN
for size in small large; do
  case $size in small) mde=0.5;; large) mde=0.295;; esac
  RUN[$size-A]=$(run "$size-A" "$STUDY/sweeps/$size.toml" "$A_TARGET" $mde)
  RUN[$size-A2]=$(run "$size-A2" "$STUDY/sweeps/$size.toml" "$A_TARGET" $mde)
  RUN[$size-B]=$(run "$size-B" "$STUDY/sweeps/$size.toml" "$B_TARGET" $mde)
done
for k in small-A small-A2 small-B large-A large-A2 large-B; do echo "$k $RUN[$k]"; done | tee "$EVID/runs/run-ids.txt"

# 3. Trace's four comparisons, markdown and JSON, exit codes kept
cmp() {  # cmp NAME A B
  local name=$1 a=$2 b=$3
  set +e
  "$PT" compare "$a" "$b" --store "$STORE" --event wrong_state --by step --max-mde-hr 1.3 \
    --at 1 --at 2 --at 3 > "$EVID/compare/$name.md"
  echo "exit $?" > "$EVID/compare/$name.exit"
  "$PT" compare "$a" "$b" --store "$STORE" --event wrong_state --by step --max-mde-hr 1.3 \
    --at 1 --at 2 --at 3 --json > "$EVID/compare/$name.json"
  set -e
}
cmp small-A-vs-A2 $RUN[small-A] $RUN[small-A2]
cmp small-A-vs-B  $RUN[small-A] $RUN[small-B]
cmp large-A-vs-A2 $RUN[large-A] $RUN[large-A2]
cmp large-A-vs-B  $RUN[large-A] $RUN[large-B]

# 4. where, on each of the six runs (JSON, for the chart)
for k in small-A small-A2 small-B large-A large-A2 large-B; do
  "$PT" where $RUN[$k] --store "$STORE" --event wrong_state --by step --at 1 --at 2 --at 3 --json \
    > "$EVID/compare/where-$k.json"
done

# 5. the naive method, head to head, on the same four pairs
PY="${STUDY_PYTHON:?set STUDY_PYTHON to the venv python}"
"$PY" "$STUDY/scripts/naive.py" "$STORE" $RUN[small-A] $RUN[small-A2] --event wrong_state --label "small A vs A'" > "$EVID/naive/small-A-vs-A2.json"
"$PY" "$STUDY/scripts/naive.py" "$STORE" $RUN[small-A] $RUN[small-B]  --event wrong_state --label "small A vs B"  > "$EVID/naive/small-A-vs-B.json"
"$PY" "$STUDY/scripts/naive.py" "$STORE" $RUN[large-A] $RUN[large-A2] --event wrong_state --label "large A vs A'" > "$EVID/naive/large-A-vs-A2.json"
"$PY" "$STUDY/scripts/naive.py" "$STORE" $RUN[large-A] $RUN[large-B]  --event wrong_state --label "large A vs B"  > "$EVID/naive/large-A-vs-B.json"
echo "main runs done"
