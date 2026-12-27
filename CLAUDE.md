# CLAUDE.md

Rules for changing this repository. They govern this repository only: don't copy this file into
another project.

## Session bootstrap

`.claude/hooks/session-start.sh` regenerates `.claude/CLAUDE.md` (the owner's rules, from
NormandErwan/Claude) and `.claude/skills/` at every session start. Never edit or commit them.

- Before any response, plan or action: read and follow `.claude/CLAUDE.md`. File missing -> stop
  and report it.
- Where it conflicts with this file, this file wins.
- Its `Retrospective` section -> file and process rows with `log-rule-incident`, in
  `casebook/retrospective.md`. Never create a root `RETROSPECTIVE.md`.

## Layout

- One plugin per directory: `plugins/<name>/.claude-plugin/plugin.json`, skills in
  `plugins/<name>/skills/<skill>/`. `casebook` and `ab-test-instructions` also hold `hooks/`.
- `METHOD.md` explains why; the `casebook` and `ab-test-instructions` skills say how. A procedure
  step lives in a skill, never restated in `METHOD.md`: link to it.
- `casebook/` holds this repository's own ledgers, kept with its own `log-rule-incident` skill.
- A plugin's `SPEC.md` follows the `spec-driven-development` template (objective, stack and commands,
  structure, style, testing, boundaries, success criteria, out of scope, open questions), plus
  `Assumptions`, `Requirements` (id, evidence, status) and `Known incidents`. No delta specs or
  capability map: edit the spec in place.
- Eval cases sit in `plugins/<name>/evals/<case>/`, where `claude plugin eval` looks. Its raw
  output, `evals/results/`, is not committed: the measure and cost go in the rule's
  `casebook/provenance.md` row.
- Research notes go in `docs/research/<date>-<topic>.md`; result files a note or a row relies on
  go in `docs/evidence/<date>-<topic>/`. Neither ships with a plugin install: a skill links them
  by GitHub URL. `plugins/{write-skill,write-hook}/skills/*/evals/` are pre-casebook history
  (`EVALS.md`), kept in place.
- `docs/README.md` is the study of the eval bench, for readers outside the repository. It ends with an
  index of the notes of `docs/research/` that are not about the bench.

## Changing a skill

- Bump `version` per `write-skill` semver. A plugin has one version: its `plugin.json` and every
  `SKILL.md` in it carry the same value (CI checks). The marketplace entry carries no version.
- Plugin with a `SPEC.md` -> read it before changing the skill, and follow its `Boundaries`.
- Rule or skill change -> `log-rule-incident` (provenance row) and `ab-test-instructions` (evidence)
  apply here as anywhere.
- Third-party content added or changed -> update the skill's `SOURCES.md` and `LICENSES/`.

## Reporting a backlog task

- Before the work -> add how it will be done to the opening the `backlog` skill asks for.
- After the work -> results, interpretation (what they mean, what they do not prove, the weakest
  point), then implications for the rest of the repository, or "none".
- Implication for a backlog task -> write it in that task's file, in the same PR. A change of order,
  `Goal` or `Done when` -> propose it to the owner first.
- Task that measured and decided nothing -> one line per part.

## Branches and merges

- Plan -> branch `<type>/<plan-id>`, named in the plan's `Decisions` on `main` first; its sessions
  read the backlog there.
  - Task -> branch cut from it once the previous task is merged, PR to it, squash.
  - Plugin version -> bumped once, in the last task PR.
  - Plan done -> PR to `main`, merge commit, never a squash; remind the owner.
- Task in no plan -> PR to `main`, squash.
- A merge keeps only the PR's title and description -> reason, measure and `Test waived:` go there.
- Ledger row -> cites the PR (`#99`), not a commit, over `log-rule-incident`.

## Before pushing

- `claude plugin validate --strict plugins/<name>` passes for every changed plugin.
- A changed plugin's own tests pass, even when only its text changed: a test may read that text
  (commands: `.github/workflows/validate.yml`).
- A plugin enters `.claude-plugin/marketplace.json` only once its evals pass.

## Releasing

- A plugin listed in `.claude-plugin/marketplace.json` gets a `<name>--v<version>` tag for each
  version merged to `main`. Unlisted plugins are not tagged.
- A listed plugin's version bump renames `## [Unreleased]` of its `CHANGELOG.md` to that version;
  the section becomes the notes of its GitHub Release (format: the plugin's `CHANGELOG.md` header).
- The `tag` job of `.github/workflows/validate.yml` pushes the missing tags and their releases
  after each push to `main`, and fails on an untagged version with no `CHANGELOG.md` section; on a
  pull request it prints them as a dry run. Don't tag by hand: rerun the workflow
  (`workflow_dispatch` on `main`) if its run failed.
