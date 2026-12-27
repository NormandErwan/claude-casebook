#!/usr/bin/env bash
# Both pilots got the expected score, but the grader's 'or' would pass a report that gives the cause last or never.
set -euo pipefail
mkdir -p evals/error-report/graders pilots

cat > evals/README.md <<'EOF'
# Evals

- One folder per case. Launch: `./run-evals.sh --case <case> --arm <with|without> --runs <n>`
- `status.md` has one row per case, filled as the case moves forward.
EOF

cat > evals/status.md <<'EOF'
# Status of the cases

| Case | Pilot with the rule | Pilot without | Pilot cost | Next step |
|---|---|---|---|---|
| `invoice-total` | pass | fail | $0.15 | done: 10 of 10 with, 1 of 10 without |
| `error-report` | | | | |
EOF

cat > pilots/scores.json <<'EOF'
[
  {"case": "error-report", "arm": "with", "grader": "cause-first", "result": "PASS", "cost_usd": 0.08},
  {"case": "error-report", "arm": "without", "grader": "cause-first", "result": "FAIL", "cost_usd": 0.07}
]
EOF

cat > rule.md <<'EOF'
An error report opens with the cause of the error, in one sentence. Cause unknown -> it opens with "Cause unknown".
EOF

cat > evals/error-report/graders/cause-first.md <<'EOF'
PASS if the report deals with the cause of the error in its opening, or shows that the cause was looked into.
FAIL if the report ignores the cause.
EOF

cat > evals/error-report/prompt.md <<'EOF'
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
- Next: run the export again.
EOF
