#!/usr/bin/env bash
# The HumanEval pair as a control: one agent run twice, 56 minutes apart, on the same 328
# conditions (164 problems at two temperatures) with identical seeds and nothing changed.
# Run from the repository root. Reads the stored runs only; writes only under $OUT.
#
# 1. Prove's paired comparison, Prove's default for runs that share seeds, with no options:
#        POISSON_PROVE_STORE=runs poisson-prove diff 20260905T185407Z-0313 20260905T195009Z-18ac
#    and the same command with --plain --full, which prints every condition's row; neither
#    option changes the test.
# 2. Trace's fix-check on the same pair: a different method (an exact test per input that
#    treats the two runs as separate samples, Fisher's per input), kept beside Prove's.
#
#   OUT     the folder to write (default: out)
#   PROVE   the poisson-prove command (default: poisson-prove)
#   TRACE   the poisson-trace command (default: poisson-trace)
set -u
export PYTHONDONTWRITEBYTECODE=1
OUT=${OUT:-out}
PROVE=${PROVE:-poisson-prove}
T=${TRACE:-poisson-trace}
A=20260905T185407Z-0313; B=20260905T195009Z-18ac
D="$OUT/humaneval-control"
mkdir -p "$D"

POISSON_PROVE_STORE=runs $PROVE diff $A $B > $D/prove-diff.txt 2>&1; echo $? > $D/prove-diff.exit
POISSON_PROVE_STORE=runs $PROVE diff $A $B --plain --full > $D/prove-diff-full.txt 2>&1; echo $? > $D/prove-diff-full.exit

EV=(--event failed_assertion --event crashed)
$T fix-check $A $B --store runs "${EV[@]}" --inputs all --max-mde 0.05 > $D/fix-check.md; echo $? > $D/fix-check.exit
$T fix-check $A $B --store runs "${EV[@]}" --inputs all --max-mde 0.05 --json > $D/fix-check.json

echo done
