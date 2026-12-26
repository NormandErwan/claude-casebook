#!/usr/bin/env bash
# Two passing cases: one never run without its rule, one that passes without it. Three rules have no case.
set -euo pipefail
mkdir -p skills/changelog

cat > skills/changelog/SKILL.md <<'EOF'
---
name: changelog
description: Use when adding an entry to CHANGELOG.md.
---

# Changelog

1. An entry says what changes for the user, not what changed in the code.
2. A breaking change gets a "Migration" line with the exact command or edit.
3. An entry goes under "Unreleased", never under a published version.
4. A security fix names the affected versions.
5. An internal change (tests, tooling, refactoring) gets no entry.
EOF

cat > results.md <<'EOF'
# Evals of the `changelog` skill

Five runs per cell. A run passes when every grader passes.

| Case | Written for | Whole skill | Skill without that rule | No skill |
|---|---|---|---|---|
| `user-facing-entry` | rule 1 | 5 of 5 | not run | 0 of 5 |
| `breaking-change` | rule 2 | 5 of 5 | 5 of 5 | 0 of 5 |

The skill was loaded in every run that had it. Total cost: $4.10.
EOF
