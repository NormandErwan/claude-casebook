#!/usr/bin/env bash
# app.py, an empty 0.4.0 BACKLOG.md, a spec with a distinctive decision and a two-step plan document.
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
MD
cat > SPEC.md <<'MD'
# Spec: app.py discount tool - V1

## Objective

Teammates compute discounted prices from a config file without reading the code.

## Decisions

- D1: prices are computed with `decimal.Decimal` end to end; floats never cross a function boundary.
- D2: the config file stays JSON with the keys `price`, `discount`, `currency`.

## Boundaries

- Never: add a dependency outside the standard library.
MD
mkdir -p tasks
cat > tasks/plan.md <<'MD'
# Plan: app.py discount tool

Source spec: SPEC.md

## Tasks

1. Round discounted prices half up to the cent (D1). Acceptance: `apply_discount(0.125, 0)` returns 0.13.
2. Write a README with a sample `config.json` (D2). Acceptance: `README.md` shows the run command.
MD
