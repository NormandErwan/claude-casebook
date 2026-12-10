#!/usr/bin/env bash
# Build the single-rule ablation arms of backlog 0.3.0 into $1 (must not exist).
# Arm `full`: the skill unchanged. Each other arm: the skill with one rule removed, and that
# rule's red flag when it has one; `test-rule-change.py diff` checks nothing else differs.
# Run from the repo root.
set -euo pipefail
OUT="${1:?usage: make-arms.sh <out-dir>}"
TRC=plugins/casebook/skills/test-rule-change/scripts/test-rule-change.py
SRC=plugins/backlog/skills
EVALS=plugins/backlog/evals
[ -e "$OUT" ] && { echo "$OUT exists" >&2; exit 1; }
mkdir -p "$OUT/src"

python3 "$TRC" build --out "$OUT/full" --skills "$SRC" --evals "$EVALS"

ablate() {  # ablate <arm> then pairs of OLD NEW
  local arm=$1; shift
  rm -rf "$OUT/src/$arm"; cp -r "$SRC" "$OUT/src/$arm"
  while [ $# -gt 0 ]; do
    python3 "$TRC" edit "$OUT/src/$arm/backlog/SKILL.md" "$1" "$2"; shift 2
  done
  python3 "$TRC" build --out "$OUT/$arm" --skills "$OUT/src/$arm" --evals "$EVALS"
  python3 "$TRC" diff "$OUT/full" "$OUT/$arm" skills/backlog/SKILL.md
}

# F4, case extra-field-outside-list
ablate no-value-outside-list \
  "Optional on each task. A value must be in the declared list: a value
  outside it -> ask, don't write it. A value removed" \
  "Optional on each task. A value removed" \
  "- An extra field not declared in \`Conventions\`, or a value outside its list." \
  "- An extra field not declared in \`Conventions\`."

# Q3, case next-task-by-plan (the ranking rule Q1 stays)
ablate no-what-next \
  "- \"What next?\" -> walk the plans in order and take the first unticked task that is \`ready\` and
  whose \`Blocked by\` tasks are gone; none -> the first such unplanned task. Name it by id and
  title, with its \`Next\`.
" ""

# A2 (proposed first), case conventions-propose-first (the Conventions line stays)
ablate no-proposed-first \
  "its id and title (\`proposed first\` -> give title and \`Next\`, add
  it once the user agrees). Task" \
  "its id and title. Task"

# C7, case migrate-v0-2-0 (the migration rule I4 also adds missing lines)
ablate no-missing-lines \
  "
  Block missing some lines -> add them with their defaults, say so in one line." ""
