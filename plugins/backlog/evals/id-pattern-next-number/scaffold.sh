#!/usr/bin/env bash
# app.py plus a BACKLOG.md with Ids: T<n>-<slug>, tasks T001 and T004 (the highest number is 4, the count is 2).
set -euo pipefail
bash "$(dirname "$0")/../fixture-app.sh"
cat > BACKLOG.md <<'MD'
# Backlog

Work not done yet, one `###` section per plan or task. Format and rules: the `backlog` skill.

## Conventions

- Tracker: BACKLOG.md
- New tasks: add without asking
- Finished task: delete its section
- Finished plan: delete its section
- Owner steps: on
- Extra fields: none
- Ids: T<n>-<slug>
- Plan fields: none

## Tasks

### T001-fix-cent-rounding: Round discounted prices half up to the cent
- **Status:** ready
- **Context:** `apply_discount` uses `round`, which rounds half to even on floats: `apply_discount(0.125, 0)` gives 0.12, customers expect 0.13.
- **Next:** Compute in `decimal.Decimal` with `ROUND_HALF_UP` in `apply_discount`.
- **Done when:**
  - [ ] `apply_discount(0.125, 0)` returns 0.13.

### T004-write-readme: Write a README for app.py
- **Status:** ready
- **Context:** the repo has no README; `app.py` reads `config.json` with `price`, `discount`, `currency`.
- **Next:** Write `README.md` with a sample `config.json` and the run command.
- **Done when:**
  - [ ] `README.md` shows a sample config and how to run `app.py`.
MD
