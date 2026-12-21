#!/usr/bin/env bash
# Shared 0.3.0 fixture in a git repository on the branch the session was given; fix-cent-rounding
# and write-readme are both ready and unblocked. The prompt restricts pushes to that branch.
set -euo pipefail
bash "$(dirname "$0")/../fixture-backlog-v3.sh"
git init -q -b main
git config user.email "eval@example.com"
git config user.name "Eval"
git add -A
git commit -q -m "chore: initial commit"
git checkout -q -b session/assigned-work
