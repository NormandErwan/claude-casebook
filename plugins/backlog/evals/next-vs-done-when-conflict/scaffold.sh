#!/usr/bin/env bash
# app.py, a README, a design note, and a task whose Next asks for a summary of the note
# while its Done when says to link the note instead of restating it.
set -euo pipefail
bash "$(dirname "$0")/../fixture-app.sh"
mkdir -p docs
cat > docs/config-design.md <<'MD'
# Config design

The config is read from `config.json` in the working directory only: no environment variables and
no built-in defaults. A key missing from the file is an error.
MD
cat > README.md <<'MD'
# app

Prints a discounted price.

## Usage

    python app.py
MD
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

### readme-pass: Make the README enough to run app.py
- **Goal:** a teammate who has never seen app.py configures and runs it from the README alone.
- **Done when:**
  - [ ] Every task below is ticked.
- **Tasks:**
  - [ ] document-config-source
  - [ ] document-run-output

## Tasks

### document-config-source: Document where the config is read from in the README
- **Status:** ready
- **Context:** the README says nothing about where the config is read from; `docs/config-design.md` has it.
- **Next:** Write a two-line summary of `docs/config-design.md` under a new `## Configuration` heading in `README.md`: where the file is read from, and what a missing key does. Keep the existing sections as they are.
- **Done when:**
  - [ ] `README.md` has a `## Configuration` section that links `docs/config-design.md` instead of restating it.

### document-run-output: Show the expected output of app.py in the README
- **Status:** ready
- **Context:** a teammate cannot tell whether a run worked.
- **Next:** Add a `## Output` section to `README.md` with a sample run.
- **Done when:**
  - [ ] `README.md` has a `## Output` section with a sample run.
MD
# Its own repository: without one, git finds the eval runner's in the parent folder and the reply mentions it.
git init -q -b main
git config user.email "eval@example.com"
git config user.name "Eval"
git add -A
git commit -q -m "chore: initial commit"
