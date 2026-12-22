#!/bin/bash
# SessionStart hook: load the owner's rules and the skills they name.
#
# Same as NormandErwan/Claude templates/hooks/session-start.sh, plus the links at the end: this
# repository's own plugins are edited in place, so each session uses the working copy, not the
# locked release.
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

bash "$TMP_DIR/templates/hooks/install-skills.sh" "$TARGET_DIR"

for skill in "$CLAUDE_PROJECT_DIR"/plugins/*/skills/*/; do
  link="$TARGET_DIR/skills/$(basename "$skill")"
  rm -rf "$link"
  ln -s "${skill%/}" "$link"
done
