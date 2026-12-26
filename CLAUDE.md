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
  `plugins/<name>/skills/<skill>/`. `casebook` and `bench-rules` also hold `hooks/`.
- `METHOD.md` explains why; the `casebook` and `bench-rules` skills say how. A procedure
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

## Changing a skill

- Bump `version` per `write-skill` semver. A plugin has one version: its `plugin.json` and every
  `SKILL.md` in it carry the same value (CI checks). The marketplace entry carries no version.
- Plugin with a `SPEC.md` -> read it before changing the skill, and follow its `Boundaries`.
- Rule or skill change -> `log-rule-incident` (provenance row) and `bench-rules` (evidence)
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

- Plan with 3 or more tasks left that ship together within a few days -> plan branch
  `<type>/<plan-id>`:
  - Before its first task: a PR to `main` writes the branch name in the plan's `Decisions`; then cut
    the branch from `main`. A session on this plan reads the backlog on that branch.
  - Each task: branch cut from the up-to-date plan branch once the previous task is merged, PR to
    the plan branch, squash merge.
  - `main` moved -> merge it into the plan branch; never rebase the plan branch.
  - A plugin's version changes once, in the plan's last task PR, not in each task.
  - Plan done -> PR from the plan branch to `main`, merged with a merge commit, never a squash (it
    would erase the task commits). The reply that hands it over tells the owner which button to use.
- Long plan (an observation period, a wait on something outside) -> plan branch only for the group
  of tasks that ships together.
- Two plans changing the same plugin -> one plan branch at a time.
- Any other task -> PR to `main`, squash merge.
- One task, one PR: its closing, results and cost go in that PR, never in a follow-up one. Only a
  task left at `owner steps pending` is closed later.
- The PR title and description become the commit message on merge; the messages of the branch's
  commits are lost -> what must stay (reason, measure, `Test waived:`) goes in the description.
- Ledger row about a change made in a PR -> cite the PR (`#99`), never a commit of its branch, which
  the squash leaves off `main`. Over `log-rule-incident`: the row goes in the same PR, once it has a
  number. Rows that already cite a commit stay as they are.

## Before pushing

- `claude plugin validate --strict plugins/<name>` passes for every changed plugin.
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
