# First use: no `BACKLOG.md`

Read when there is no `BACKLOG.md`, before writing anything. The default block is in `SKILL.md`,
`Conventions`.

- Ask the user each line of the default block, in one message, default first. Give the
  `Extra fields` example `Priority: P1|P2|P3, Area: docs|evals` and the `Ids` forms with one id
  each (`run-evals`, `T001`, `T001-run-evals`). "Defaults" or no preference -> defaults. Write only
  the chosen values, then the task.
- `Tracker` is GitHub issues (named in the request or the answer) -> also ask how plans are
  grouped, with the other questions, and write the answer on the `Tracker` line as
  `plans as <grouping>`:
  - (a) a parent issue with sub-issues (default: native progress, agents maintain it with the
    sub-issue tools)
  - (b) a GitHub Project (no agent tool creates or updates it)
  - (c) milestones (release- and date-oriented)
- The repo's agent instructions (`CLAUDE.md`, `AGENTS.md`) name no tracker for a planning tool ->
  propose a line naming this backlog as the task list of planning tools such as
  `planning-and-task-breakdown`, so they do not write `tasks/todo.md` beside it. Add it only if
  the user agrees; the reply says whether it was added.
