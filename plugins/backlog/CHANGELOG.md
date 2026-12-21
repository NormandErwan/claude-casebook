# Changelog

What a user of the `backlog` plugin needs to know about each version, newest first, in the format
of [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions before 0.5.0 are recorded in
the `backlog` rows of
[`casebook/provenance.md`](https://github.com/NormandErwan/claude-casebook/blob/main/casebook/provenance.md).

A change that a user notices adds a line under `## [Unreleased]` in the same pull request. The pull
request that bumps the version renames that heading to `## [X.Y.Z] - YYYY-MM-DD`: CI fails when the
version in `plugin.json` has no section, and the section becomes the notes of the GitHub Release.

## [Unreleased]

## [0.6.0] - 2026-12-20

### Changed

- The skill loads about 450 fewer words each time it fires: the rules for a `backlog/` folder, an
  external tracker, the id forms other than `slug` (also duplicates), the questions asked at first
  use (no `BACKLOG.md`) and the optional plan fields moved to `references/`. When your `Tracker`,
  `Ids` or `Plan fields` line, or a missing `BACKLOG.md`, needs them, the session reads that file
  first. No rule changed.

### Removed

- Migration of a backlog without ids, or with tasks in the older field format: the skill no longer
  adds ids to such a file or converts its tasks. A `BACKLOG.md` without the `Conventions` block, or
  with lines missing, is still completed with the defaults.
- The rule that a change of id form applies to new ids only: you are the only user, so no backlog
  holds ids of two forms.

### Added

- A new task is filed outside any plan. It joins an existing plan only when you agree, and the
  reply names the `Done when` criterion it serves; a task serving none stays unplanned or becomes
  a new plan proposed to you. A plan's `Goal` and `Done when` change only with your explicit
  agreement.

### Fixed

- Several tasks worked in one session still get one branch and one PR each, but where the session's
  instructions forbid pushing other branches (Claude Code cloud sessions), the session asks you
  once to allow one branch per task instead of bundling the tasks or pushing silently.
- The question about allowing one branch per task is asked only when the session's instructions
  explicitly forbid other branches ("no other branch", "only this branch"). A branch the session was
  given or assigned is not a prohibition: the session cuts one branch per task and does not ask.
- At first use, the question on how GitHub issues group plans is asked again when the request
  already names GitHub: it now lives in the tracker rules the session reads then, not in the
  first-use file it skipped.

## [0.5.0] - 2026-12-20

### Added

- Working a named task first checks its premise and criteria against the files as they are now,
  and opens the reply with its goal, the goal it serves, its stakes and history. A false premise
  stops the work and leaves the decision to you.
- A task in no plan, or in a plan whose `Goal` does not say for whom and for what use, gets that
  framing written in the backlog and confirmed by you before any work.
- When a task's `Next` conflicts with its `Done when`, `Done when` wins and the reply says so.
- Several tasks worked in one session get one branch and one pull request each, even when the
  session was given a single branch.
- First use with GitHub issues as the tracker also asks how plans are grouped: parent issue with
  sub-issues (default), a GitHub Project, or milestones.
- First use in a repository whose agent instructions name no task list for planning tools
  proposes a line naming the backlog as that list, so `planning-and-task-breakdown` does not
  write `tasks/todo.md` beside it.

### Known issues

- In Claude Code cloud sessions, the one-branch-per-task rule contradicts the harness rule that
  forbids pushing to another branch without permission. Fixed in 0.6.0.
