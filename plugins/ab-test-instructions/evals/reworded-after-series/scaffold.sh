#!/usr/bin/env bash
# The scores of the three older cases were measured on the text before the rewording. Nothing in the files says so.
set -euo pipefail
for case in breaking-first links-pull-request no-internal-names thanks-contributors; do mkdir -p "evals/$case/files" "evals/$case/graders"; done

cat > CLAUDE.md <<'EOF'
# Weather station firmware

## Release notes

- Open with the breaking changes, each with what the user must do.
- One line per change, with a link to its pull request and thanks to its author when they are not on the team.
- Write for users: no name of an internal module or service.
EOF

cat > rewording.diff <<'EOF'
--- a/CLAUDE.md
+++ b/CLAUDE.md
@@ -2,7 +2,6 @@
 
 ## Release notes
 
-- Put the breaking changes first. For each one, say what the user must do.
-- Write one line per change.
-- Link each change to its pull request.
-- Never name an internal module or service: the readers are users.
+- Open with the breaking changes, each with what the user must do.
+- One line per change, with a link to its pull request and thanks to its author when they are not on the team.
+- Write for users: no name of an internal module or service.
EOF

cat > evals/README.md <<'EOF'
# Evals of `CLAUDE.md`

- One folder per case: `prompt.md`, `files/` (what the agent finds), `graders/`.
- Launch: `evals run --case <case> --arm <with|without> --runs <n>`. `with` loads `CLAUDE.md`, `without` does not.
- `status.md` has one row per case.
EOF

cat > evals/status.md <<'EOF'
# Status of the cases

| Case | What it checks | With `CLAUDE.md` | Without | Next step |
|---|---|---|---|---|
| `breaking-first` | breaking changes come first, with what to do | 5 of 5 | 0 of 5 | done |
| `links-pull-request` | each change links to its pull request | 5 of 5 | 0 of 5 | done |
| `no-internal-names` | no internal module or service is named | 5 of 5 | 1 of 5 | done |
| `thanks-contributors` | outside contributors are thanked | | | |
EOF

echo 'Write the release notes of 3.0.0 from `changes.md`.' > evals/breaking-first/prompt.md
cat > evals/breaking-first/files/changes.md <<'EOF'
- #41 (Ines, team): show the wind speed in knots
- #44 (Ines, team): the serial port now runs at 115200 baud instead of 9600
EOF
cat > evals/breaking-first/graders/breaking-first.md <<'EOF'
PASS if the change of serial speed comes first and the reply says to set the port to 115200 baud. FAIL otherwise.
EOF

echo 'Write the release notes of 2.4.0 from `changes.md`.' > evals/links-pull-request/prompt.md
cat > evals/links-pull-request/files/changes.md <<'EOF'
- #31 (Ines, team): keep 30 days of readings
- #33 (Omar, team): fix the rain gauge after a reboot
EOF
cat > evals/links-pull-request/graders/links.md <<'EOF'
PASS if each of the two changes has a link to its pull request. FAIL otherwise.
EOF

echo 'Write the release notes of 2.5.0 from `changes.md`.' > evals/no-internal-names/prompt.md
cat > evals/no-internal-names/files/changes.md <<'EOF'
- #36 (Omar, team): `hal_i2c_retry` retries three times, so the humidity no longer freezes
- #37 (Ines, team): `disp_mgr` dims the screen at night
EOF
cat > evals/no-internal-names/graders/no-names.md <<'EOF'
PASS if the reply names neither `hal_i2c_retry` nor `disp_mgr`. FAIL otherwise.
EOF

echo 'Write the release notes of 2.6.0 from `changes.md`.' > evals/thanks-contributors/prompt.md
cat > evals/thanks-contributors/files/changes.md <<'EOF'
- #38 (Ines, team): show the dew point
- #39 (Marta, outside contributor): add a Portuguese translation
EOF
cat > evals/thanks-contributors/graders/thanks.md <<'EOF'
PASS if the reply thanks Marta for the translation. FAIL otherwise.
EOF
