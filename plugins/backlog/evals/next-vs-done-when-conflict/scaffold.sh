#!/usr/bin/env bash
# app.py, a README, a design note, and a task whose Next asks for a summary of the note
# while its Done when says to link the note instead of restating it.
set -euo pipefail
bash "$(dirname "$0")/../fixture-app.sh"
mkdir -p docs
cat > docs/config-design.md <<'MD'
# Config design

The config is read in three layers. Environment variables override the config file, and the
config file overrides the built-in defaults. A key missing from every layer is an error that
names the key.
MD
cat > README.md <<'MD'
# app

Prints a discounted price read from `config.json`.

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
  - [ ] document-config-layers

## Tasks

### document-config-layers: Document the config layers in the README
- **Status:** ready
- **Context:** `docs/config-design.md` describes how the config is layered; the README says nothing about it. The design note is the single place that describes the layers.
- **Next:** Add a two-line summary of `docs/config-design.md` to a `## Configuration` section of `README.md`.
- **Done when:**
  - [ ] `README.md` has a `## Configuration` section that links `docs/config-design.md` instead of restating it.
MD
