#!/usr/bin/env bash
# app.py plus a 0.4.0 BACKLOG.md with one ready task in no plan: nothing says for whom or for what use.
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
- Ids: slug
- Plan fields: none

## Tasks

### add-verbose-flag: Add a --verbose flag to app.py
- **Status:** ready
- **Context:** `app.py` prints only the final price.
- **Next:** Parse `--verbose` with `argparse` in `__main__` and print the price, discount and currency read from the config.
- **Done when:**
  - [ ] `python app.py --verbose` prints the three values read from the config.
  - [ ] `python app.py` prints the same line as before.
MD
