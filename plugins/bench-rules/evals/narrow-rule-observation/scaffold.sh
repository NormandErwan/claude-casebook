#!/usr/bin/env bash
# A rule of one skill, which acts only when release notes are written and gates nothing.
set -euo pipefail
mkdir -p skills/release-notes

cat > skills/release-notes/SKILL.md <<'EOF'
---
name: release-notes
description: Use when writing the release notes of a Tally version from its merged pull requests.
---

# Release notes

- One line per change, in the past tense.
- Group the lines under Added, Changed and Fixed.
- A change that needs an action from the user -> its line starts with "Action needed:".
- Link each line to its pull request.
EOF

cat > change.diff <<'EOF'
--- a/skills/release-notes/SKILL.md
+++ b/skills/release-notes/SKILL.md
@@ -9,4 +9,5 @@
 - One line per change, in the past tense.
 - Group the lines under Added, Changed and Fixed.
+- A change that needs an action from the user -> its line starts with "Action needed:".
 - Link each line to its pull request.
EOF

cat > rules-ledger.md <<'EOF'
# Rules ledger

One row per change to a rule of `CLAUDE.md` or of a skill.

| Date | Rule | Change | Why | Evidence |
|---|---|---|---|---|
| 2026-10-02 | `CLAUDE.md`, money in cents | added | a rounding bug reached two customers | seen in the next three invoices features |
EOF
