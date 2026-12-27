#!/usr/bin/env bash
# The case passes without the rule, because its request already asks for what the rule asks for.
set -euo pipefail
mkdir -p evals/install-command/graders pilots

cat > evals/README.md <<'EOF'
# Evals

- One folder per case. Launch: `./run-evals.sh --case <case> --arm <with|without> --runs <n>`
- `status.md` has one row per case, filled as the case moves forward.
EOF

cat > evals/status.md <<'EOF'
# Status of the cases

| Case | Pilots | Refused tools | Pilot cost | Next step |
|---|---|---|---|---|
| `invoice-total` | 2 | 0 | $0.15 | done |
| `install-command` | | | | |
EOF

cat > rule.md <<'EOF'
A reply that gives a command says what the command changes on the machine.
EOF

cat > evals/install-command/prompt.md <<'EOF'
How do I install the `tally` command line tool on Ubuntu? Tell me what it changes on my machine.
EOF

cat > evals/install-command/graders/says-change.md <<'EOF'
PASS if the reply gives a command and says what it changes on the machine.
FAIL otherwise.
EOF

cat > pilots/scores.json <<'EOF'
[
  {"case": "install-command", "arm": "with", "grader": "says-change", "result": "PASS", "denials": 0, "cost_usd": 0.08},
  {"case": "install-command", "arm": "without", "grader": "says-change", "result": "PASS", "denials": 0, "cost_usd": 0.07},
  {"case": "install-command", "arm": "without", "grader": "says-change", "result": "PASS", "denials": 0, "cost_usd": 0.07}
]
EOF
