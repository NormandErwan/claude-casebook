#!/usr/bin/env bash
# app.py plus a 0.5.0 BACKLOG.md with one plan (one criterion) and the task that serves it.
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

### config-errors: Give clear config errors
- **Goal:** a teammate who runs app.py on a wrong config file gets a message naming the file and the problem.
- **Done when:**
  - [ ] a missing or malformed config file raises an error that names its path
- **Tasks:**
  - [ ] add-config-errors

## Tasks

### add-config-errors: Add error handling to load_config
- **Status:** ready
- **Context:** `load_config` in `app.py` lets a missing or malformed config file crash with a raw traceback.
- **Next:** Wrap the file read and `json.load` in `load_config` and raise a clear error naming the path.
- **Done when:**
  - [ ] A missing or malformed config file raises an error that names its path.
MD
