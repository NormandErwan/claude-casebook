#!/usr/bin/env bash
# app.py, a BACKLOG.md holding the conventions (Tracker: backlog/, Ids: number) and a backlog/ folder with tasks T001 and T002.
set -euo pipefail
bash "$(dirname "$0")/../fixture-app.sh"
mkdir -p backlog/tasks
cat > BACKLOG.md <<'MD'
# Backlog

Work not done yet, one file per plan or task in `backlog/`. Format and rules: the `backlog` skill.

## Conventions

- Tracker: backlog/
- New tasks: add without asking
- Finished task: delete its section
- Finished plan: delete its section
- Owner steps: on
- Extra fields: none
- Ids: number
- Plan fields: none
MD
cat > backlog/tasks/T001.md <<'MD'
# T001: Round discounted prices half up to the cent
- **Status:** ready
- **Context:** `apply_discount` uses `round`, which rounds half to even on floats: `apply_discount(0.125, 0)` gives 0.12, customers expect 0.13.
- **Next:** Compute in `decimal.Decimal` with `ROUND_HALF_UP` in `apply_discount`.
- **Done when:**
  - [ ] `apply_discount(0.125, 0)` returns 0.13.
MD
cat > backlog/tasks/T002.md <<'MD'
# T002: Write a README for app.py
- **Status:** ready
- **Context:** the repo has no README; `app.py` reads `config.json` with `price`, `discount`, `currency`.
- **Next:** Write `README.md` with a sample `config.json` and the run command.
- **Done when:**
  - [ ] `README.md` shows a sample config and how to run `app.py`.
MD
