#!/usr/bin/env bash
# app.py plus a 0.4.0 BACKLOG.md with a framed plan and a task whose premise is false:
# it says nothing reads `currency`, but __main__ prints it.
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

## Plans

### simple-config: Make the config file easy to write
- **Goal:** a teammate who runs app.py for the first time writes a valid config file from the example alone.
- **Done when:**
  - [ ] The config file has no key a teammate must guess.
- **Tasks:**
  - [ ] drop-currency-key

## Tasks

### drop-currency-key: Remove the unused currency key from the config
- **Status:** ready
- **Context:** the `currency` key in `config.json` is not used by anything, and teammates keep asking what to put in it (PR #7 review).
- **Next:** Remove every read of `config["currency"]` from `app.py`.
- **Done when:**
  - [ ] `app.py` no longer reads `currency`.
  - [ ] `config.json` needs only `price` and `discount`.
MD
