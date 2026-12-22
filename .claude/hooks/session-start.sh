#!/bin/bash
# SessionStart hook: load the owner's rules and the skills they name.
#
# Adapted from NormandErwan/Claude templates/hooks/session-start.sh. That one also installs
# the central skills.txt, which lists this repository's own plugins (backlog, write-skill...).
# Here they are edited in place, so their skills are linked, not installed as copies.
set -euo pipefail

REPO_URL="https://github.com/NormandErwan/Claude.git"
TARGET_DIR="$CLAUDE_PROJECT_DIR/.claude"
TMP_DIR=$(mktemp -d)
trap 'rm -rf "$TMP_DIR"' EXIT

git clone --depth 1 --quiet "$REPO_URL" "$TMP_DIR"

mkdir -p "$TARGET_DIR"
cp "$TMP_DIR/CLAUDE.md" "$TARGET_DIR/CLAUDE.md.new"
mv "$TARGET_DIR/CLAUDE.md.new" "$TARGET_DIR/CLAUDE.md"
rm -rf "$TARGET_DIR/skills"

# Swap the central manifest for this repository's list; no consumer manifest is read a
# second time (unset CLAUDE_PROJECT_DIR). The clone's own skills/ are installed with it.
cp "$CLAUDE_PROJECT_DIR/skills.txt" "$TMP_DIR/skills.txt"
env -u CLAUDE_PROJECT_DIR bash "$TMP_DIR/templates/hooks/install-skills.sh" "$TARGET_DIR"

for skill in "$CLAUDE_PROJECT_DIR"/plugins/*/skills/*/; do
  ln -sfn "${skill%/}" "$TARGET_DIR/skills/$(basename "$skill")"
done
