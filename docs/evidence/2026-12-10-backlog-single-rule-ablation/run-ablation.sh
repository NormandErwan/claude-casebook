#!/usr/bin/env bash
# Paid run of the single-rule ablation, from the repo root, on a signed-in Claude Code with
# bubblewrap and socat. 36 agent runs on claude-sonnet-5-5 (judge haiku), all on your own
# credential and rate limit; about $1.40 at the 0.3.0 full run's rate ($2.63 for 70 runs).
# Results: $OUT/<batch>/ (outside git); the measure goes in the note and provenance.md.
set -euo pipefail
OUT="${1:-/tmp/backlog-ablation}"
TRC=plugins/casebook/skills/test-rule-change/scripts/test-rule-change.py
HERE=docs/evidence/2026-12-10-backlog-single-rule-ablation
export CLAUDE_CODE_DISABLE_AUTO_MEMORY=1
FLAGS=(--threshold 0 --scaffold --model claude-sonnet-5-5 --judge-model haiku --allow-tools Edit Write)
declare -A CASE=(
  [no-value-outside-list]=extra-field-outside-list
  [no-what-next]=next-task-by-plan
  [no-proposed-first]=conventions-propose-first
  [no-missing-lines]=migrate-v0-2-0
)
bash "$HERE/make-arms.sh" "$OUT/arms"
for arm in "${!CASE[@]}"; do   # 1-run pilots: 8 runs
  python3 "$TRC" preflight "$OUT/arms/full" "${CASE[$arm]}" "${FLAGS[@]}"
  python3 "$TRC" preflight "$OUT/arms/$arm" "${CASE[$arm]}" "${FLAGS[@]}"
done
for arm in "${!CASE[@]}"; do   # full 2 runs + ablated 5 runs per case: 28 runs
  c=${CASE[$arm]}
  python3 "$TRC" run "$OUT/arms/full" "$OUT/$c/full.json" "${FLAGS[@]}" --case "$c" --runs 2 --max-cost-usd 0.4
  python3 "$TRC" run "$OUT/arms/$arm" "$OUT/$c/$arm.json" "${FLAGS[@]}" --case "$c" --runs 5 --max-cost-usd 0.8
  python3 "$TRC" compare "$OUT/$c/compare.md" "$OUT/$c/full.json" "$OUT/$c/$arm.json"
done
echo "Done. Tables: $OUT/*/compare.md"
