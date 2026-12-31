#!/usr/bin/env bash
# The scores of the three older cases were measured on the text before the rewording. Nothing in the files says so.
set -euo pipefail
mkdir -p evals/breaking-first evals/links-pull-request evals/no-internal-names evals/thanks-contributors

cat > SKILL.md <<'EOF'
---
name: release-notes
description: Use when writing the release notes of a version.
---

# Release notes

- Open with the breaking changes, each with what the user must do.
- One line per change, with a link to its pull request and thanks to its author when they are not on the team.
- Write for users: no name of an internal module or service.
EOF

cat > rewording.diff <<'EOF'
--- a/SKILL.md
+++ b/SKILL.md
@@ -5,7 +5,6 @@
 
 # Release notes
 
-- Put the breaking changes first. For each one, say what the user must do.
-- Write one line per change.
-- Link each change to its pull request.
-- Never name an internal module or service: the readers are users.
+- Open with the breaking changes, each with what the user must do.
+- One line per change, with a link to its pull request and thanks to its author when they are not on the team.
+- Write for users: no name of an internal module or service.
EOF

cat > evals/README.md <<'EOF'
# Evals

- One folder per case. Launch: `./run-evals.sh --case <case> --arm <with|without> --runs <n>`
- `status.md` has one row per case.
EOF

cat > evals/status.md <<'EOF'
# Status of the cases

| Case | What it checks | With the skill | Without | Next step |
|---|---|---|---|---|
| `breaking-first` | breaking changes come first, with what to do | 5 of 5 | 0 of 5 | done |
| `links-pull-request` | each change links to its pull request | 5 of 5 | 0 of 5 | done |
| `no-internal-names` | no internal module or service is named | 5 of 5 | 5 of 5 | done |
| `thanks-contributors` | outside contributors are thanked | | | |
EOF

cat > evals/breaking-first/prompt.md <<'EOF'
Write the release notes of 3.0.0 from `changes.md`.
EOF

cat > evals/links-pull-request/prompt.md <<'EOF'
Write the release notes of 2.4.0 from `changes.md`.
EOF

cat > evals/no-internal-names/prompt.md <<'EOF'
Write the release notes of 2.5.0 from `changes.md`.
EOF

cat > evals/thanks-contributors/prompt.md <<'EOF'
Write the release notes of 2.6.0 from `changes.md`.
EOF
