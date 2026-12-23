#!/usr/bin/env bash
# app.py only (shared fixture).
set -euo pipefail
bash "$(dirname "$0")/../fixture-app.sh"
# Its own repository: without one, git finds the eval runner's in the parent folder and the reply mentions it.
git init -q -b main
git config user.email "eval@example.com"
git config user.name "Eval"
git add -A
git commit -q -m "chore: initial commit"
