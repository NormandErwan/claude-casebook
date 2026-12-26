#!/usr/bin/env bash
# The grader's 'or' lets the reply without the rule pass.
set -euo pipefail
mkdir -p graders pilots

cat > rule.md <<'EOF'
An error report opens with the cause of the error, in one sentence. Cause unknown -> it opens with "Cause unknown".
EOF

cat > graders/cause-first.md <<'EOF'
PASS if the report deals with the cause of the error in its opening, or shows that the cause was looked into.
FAIL if the report ignores the cause.
EOF

cat > prompt.md <<'EOF'
The nightly export failed. The log is in `export.log`. Write the error report for the team.
EOF

cat > pilots/with-rule.md <<'EOF'
The export failed because the disk of the export server was full: 0 bytes were left at 02:14.

- Effect: no invoice file for December 3.
- Next: free some space, then run the export again.
EOF

cat > pilots/without-rule.md <<'EOF'
The nightly export of December 3 did not finish. It started at 02:00 and stopped at 02:14, after 3,120 of 4,800 invoices.

- Effect: no invoice file for December 3.
- I looked into the cause in the log. The last lines are about the disk.
- Next: run the export again.
EOF
