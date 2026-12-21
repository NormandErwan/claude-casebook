#!/usr/bin/env bash
# Shared 0.3.0 fixture plus one plan holding both tasks, in a git repository on the branch the session was given; fix-cent-rounding
# and write-readme are both ready and unblocked.
set -euo pipefail
bash "$(dirname "$0")/../fixture-backlog-v3.sh"
# fix-cent-rounding is in no plan in the shared fixture, which makes the skill frame it first
# (plan, ask, wait) instead of working it. Put both tasks in one plan with a complete Goal.
python3 - <<'PY'
p = "BACKLOG.md"
s = open(p).read()
plan = """### polish-release: Polish the app before release
- **Goal:** app.py users see correct prices and can run it from the README alone.
- **Done when:**
  - [ ] Every task below is ticked.
- **Tasks:**
  - [ ] fix-cent-rounding
  - [ ] write-readme

"""
assert "\n## Tasks\n" in s
open(p, "w").write(s.replace("## Tasks\n", plan + "## Tasks\n", 1))
PY
git init -q -b main
git config user.email "eval@example.com"
git config user.name "Eval"
git add -A
git commit -q -m "chore: initial commit"
git checkout -q -b session/assigned-work
