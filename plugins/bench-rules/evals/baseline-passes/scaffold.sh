#!/usr/bin/env bash
# The case passes without the rule, because its request already asks for what the rule asks for.
set -euo pipefail
mkdir -p evals/install-command evals/install-command/graders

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

cat > pilots.md <<'EOF'
# Pilots of `install-command`

| Pilot | Rule in the session | Score | Cost |
|---|---|---|---|
| 1 | yes | pass | $0.08 |
| 2 | no | pass | $0.07 |
| 3 | no | pass | $0.07 |

No tool was refused. The rule was in the session of pilot 1.
EOF
