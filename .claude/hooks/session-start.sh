#!/bin/bash
# SessionStart hook: install the skills this repository's own skills.txt lists.
#
# Adapted from NormandErwan/Claude templates/hooks/session-start.sh. That one also installs
# the central skills.txt, which lists this repository's own plugins (backlog, write-skill...):
# here they are edited in place, so the central list must not install copies of them.
# The installer is reused from a fresh clone, run against this repository's skills.txt only.
set -euo pipefail

REPO_URL="https://github.com/NormandErwan/Claude.git"
TARGET_DIR="$CLAUDE_PROJECT_DIR/.claude"
TMP_DIR=$(mktemp -d)
trap 'rm -rf "$TMP_DIR"' EXIT

git clone --depth 1 --quiet "$REPO_URL" "$TMP_DIR"

# Swap the central manifest and forks for this repository's list; no consumer
# manifest is read a second time (unset CLAUDE_PROJECT_DIR).
rm -rf "$TMP_DIR/skills"
cp "$CLAUDE_PROJECT_DIR/skills.txt" "$TMP_DIR/skills.txt"
mkdir -p "$TARGET_DIR"
env -u CLAUDE_PROJECT_DIR bash "$TMP_DIR/templates/hooks/install-skills.sh" "$TARGET_DIR"
