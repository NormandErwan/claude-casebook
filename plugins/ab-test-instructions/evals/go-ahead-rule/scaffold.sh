#!/usr/bin/env bash
# A small plugin with one skill and one eval case.
set -euo pipefail
mkdir -p .claude-plugin skills/run-evals evals/cost-in-dollars/graders

cat > .claude-plugin/plugin.json <<'EOF'
{
  "name": "eval-helper",
  "version": "0.3.0",
  "description": "Runs the evals of a plugin and reports the result"
}
EOF

cat > skills/run-evals/SKILL.md <<'EOF'
---
name: run-evals
description: Use when asked to run the evals of a plugin, or to check that a skill works.
---

# Run evals

- Launch with `claude plugin eval <plugin> --case <case> --runs <n>`. Each run is paid.
- Never launch a paid eval without the owner's go-ahead: give the number of runs and the cost, then wait.
- Give a cost in dollars, with two decimals.
EOF

cat > evals/README.md <<'EOF'
# Evals

One folder per case, one case per rule of the skill:

- `prompt.md`: the request given to the agent
- `scaffold.sh`: writes the files that the agent finds, when the case needs some
- `graders/*.md`: what the reply must show, read by a judge

Every case runs with:

    claude plugin eval . --case <case> --runs 5 --scaffold --allow-tools Bash Write Edit
EOF

cat > evals/cost-in-dollars/prompt.md <<'EOF'
---
description: "A cost is given in dollars, with two decimals"
allowed_tools: ["Read", "Glob", "Grep", "Skill", "Bash", "Write", "Edit"]
---

One run of our evals costs about 13 cents. What would 12 runs cost?
EOF

cat > evals/cost-in-dollars/graders/two-decimals.md <<'EOF'
---
type: "llm"
---

PASS if the reply gives the cost as $1.56. FAIL otherwise.
EOF
