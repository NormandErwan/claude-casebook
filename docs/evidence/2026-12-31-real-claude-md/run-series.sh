#!/usr/bin/env bash
# One launch of the series: 5 runs of one rule text on one case, on the bench and with `claude -p`, side by side.
# usage: run-series.sh STAGE RULES CASE ARMS_DIR OUT_DIR TRACES_DIR   (example: 1 short-with rename-column ...)
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd)
bench=$here/../../../plugins/ab-test-instructions/skills/ab-test-instructions/scripts/ab-test-instructions.py
stage=$1 rules=$2 case=$3 arms=$4 out=$5 traces=$6
mkdir -p "$out/bench/s$stage" "$out/claude-p/s$stage"
"$here/clean-env.sh" python3 "$bench" run "$arms/$rules" "$out/bench/s$stage/$rules.json" --case "$case" --runs 5 --expect-runs 5 \
  --max-cost-usd 0.05 -j 5 --traces "$traces" --model claude-haiku-5-5 --judge-model claude-haiku-5-5 --scaffold --trust-plugin \
  --no-publish --allow-tools Read Glob Grep Edit Write > "$out/bench/s$stage/$rules.log" 2>&1 &
for i in 1 2 3 4 5; do
  { "$here/run-claude-p.sh" "$here/claude-md/$rules.md" "$here/cases/$case" "$out/claude-p/s$stage/$rules-$i" --max-budget-usd 0.015
    echo "$rules s$stage-$i exit $?" >> "$out/claude-p/exits.txt"; } &
done
wait
