---
name: backlog
version: 0.6.0
description: Use when the user defers work or puts it out of scope ("later", "not now", "note it", "remind me", "out of scope"), when work is found mid-session but left undone, or when a plan has steps beyond this session; also when a task in the repo's backlog (BACKLOG.md, or the issue tracker it names) is named, started, finished or dropped.
---

# Backlog

The backlog is work not done yet, one task each, written as a short handoff a fresh session can
start from alone. Plans group tasks around a goal. The repo's root `BACKLOG.md` always holds the
conventions. The tasks and plans live in it, in a `backlog/` folder it names (one file per plan
or task), or in an external tracker it names.

## Conventions

Read the `## Conventions` block of `BACKLOG.md` first. Its values override this skill.

No `BACKLOG.md` -> before writing anything, ask the user each line of the block below, in one
message, default first; give the `Extra fields` example `Priority: P1|P2|P3, Area: docs|evals`,
and the `Ids` forms with one id each (`run-evals`, `T001`, `T001-run-evals`). "Defaults" or no
preference -> defaults. Write only the chosen values, then the task:

```
# Backlog

Work not done yet, one `###` section per plan or task. Format and rules: the `backlog` skill.

## Conventions

- Tracker: BACKLOG.md                 (or: backlog/, or: <external tracker>, <project>, plans as <grouping>)
- New tasks: add without asking       (or: proposed first)
- Finished task: delete its section   (or: move to BACKLOG-archive.md)
- Finished plan: delete its section   (or: move to BACKLOG-archive.md)
- Owner steps: on                     (or: off)
- Extra fields: none                  (or: <Name>: <value>|<value>, <Name>: text)
- Ids: slug                           (or: number, number-slug, or a pattern with <n> and <slug>, like <slug>-<n>)
- Plan fields: none                   (or: Boundaries, Out of scope, Open questions, Assumptions, Decisions)

## Tasks
```

- First use and `Tracker` is GitHub issues (named in the request or in the answer) -> also ask how
  plans are grouped, with the other questions: (a) a parent issue with sub-issues (default: native
  progress, agents maintain it with the sub-issue tools), (b) a GitHub Project (no agent tool creates
  or updates it), (c) milestones (release- and date-oriented). Write the answer on the `Tracker`
  line as `plans as <grouping>`.
- `Tracker: backlog/` -> `Folder mode` below: one line saying the tasks and plans live there
  replaces `## Plans` and `## Tasks`; wherever a line says section or `BACKLOG-archive.md`, read
  file or `backlog/archive/`.
- External tracker -> one line saying where the tasks live replaces `## Tasks`; tasks and plans
  follow `External tracker` below; a finished task's issue is closed.
- `move to BACKLOG-archive.md` -> wherever this skill says delete a task or a plan, move its
  section to the end of that file; a task's `Status` set to `done (<PR>)` or
  `dropped: <reason>`.
- `Owner steps: off` -> no `Owner steps` field or `owner steps pending` status; the rules
  naming them do not apply.
- First use (no `BACKLOG.md`) and the repo's agent instructions (`CLAUDE.md`, `AGENTS.md`) name no
  tracker for a planning tool -> propose adding a line that names this backlog as the task list of
  planning tools such as `planning-and-task-breakdown`, so they do not write `tasks/todo.md`
  beside it; add it only if the user agrees, the reply says whether it was added.
- `BACKLOG.md` without the block -> add the default block under its header, say so in one line.
  Block missing some lines -> add them with their defaults, say so in one line.

## Ids

- Each task and plan gets an id when it is created, in the form the `Ids` line gives:
  - `<slug>`: 2-4 lowercase ASCII words from its title, joined by hyphens, like a git branch name
    (`run-casebook-evals`).
  - `<n>`: `T` and a number for a task, `P` and a number for a plan (`T007`, `P002`). Each kind
    counts apart: one more than the highest number that kind uses in the backlog, its archive and
    the default branch's copy, read at the `<n>` position of the pattern only (`fix-utf8-bug` holds
    none), written with 3 digits; the first is `001`.
  - `slug` is `<slug>`, `number` is `<n>`, `number-slug` is `<n>-<slug>`
    (`T007-run-casebook-evals`). A pattern is any text around them (`<slug>-<n>`).
- Unique among the tasks and plans; a slug collision -> add a word. A form change applies to
  new ids only.
- An id never changes, even when the title does. `Blocked by` and a plan's `Tasks` cite ids.
- Two branches can take the same `<n>` or the same slug. Two tasks or plans with one id (in
  folder mode, a merge conflict on one file name) -> keep the one added first; give the later one
  a new id of its form (the next `<n>`, or its slug with a word added), rewrite every reference
  to it, say so in one line. The only case where an id changes.
- External tracker: the issue number is the id.
- `BACKLOG.md` whose tasks have no id (an older version) -> on the first edit, in one commit:
  give every task its id, rewrite every `Blocked by` from title to id, add the `Conventions`
  lines the block lacks with their defaults, and change the header to "one `###` section per
  plan or task". Say so in one line.

## Add a task

- Not for: a question, or an edit done in this session.
- Add it, reply with one line: its id and title (`proposed first` -> give title and `Next`, add
  it once the user agrees). Task has `Owner steps` -> the reply also gives them, numbered, as
  written.
- Search the backlog first. A matching task gets extended, not duplicated.
- Add the task outside any plan. It joins an existing plan only when the user agrees, and the
  reply names the plan's `Done when` criterion it serves. A task serving no criterion stays
  unplanned, or becomes a new plan proposed to the user.
- One task fits one PR. Larger work -> several tasks linked by `Blocked by`, and a plan when
  they share a goal.
- Slice by result, not by layer: a task delivers one path through the layers. A title with "and",
  work over one session or more than three criteria -> split it.

## Format

```
### <id>: <Imperative title>
- **Status:** ready | in progress (<branch>) | blocked: <reason> | needs owner: <decision> | owner steps pending
- **Blocked by:** <id>, <id>                   (omit when none)
- **Source:** <link to the spec or plan document>   (omit when none)
- **<Extra field>:** <value>                   (only fields declared in Conventions; omit when no value)
- **Context:** <why, what is settled, links: short>
- **Next:** <first concrete step>
- **Ruled out:**                               (omit when none)
  - <approach tried> -> <result, link>
- **Done when:**
  - [ ] <testable criterion>
- **Owner steps:** <when: after merge, before merge...>   (omit when none)
  1. <action>: `<exact command>`
     - Check: <what the owner sees when it worked>
     - Undo: <how to roll back, or "nothing to undo">
- **Out of scope:** <what not to touch>        (omit when none)
```

- Title: imperative, unique in the backlog. It can change; the id stays.
- `Status`:
  - `ready`: can start now.
  - `in progress (<branch>)`: a session works on it on that branch.
  - `blocked: <reason>`: waits on something outside the backlog (time, access, an event).
  - `needs owner: <decision>`: waits on a decision only the owner can make.
  - `owner steps pending`: the agent's part is done; waits on the owner running `Owner steps`.
- `Blocked by`: ids of the tasks that must be done first. An id no longer in the file (or a
  closed issue) means that task is done or dropped.
- Extra fields: declared in `Conventions` as `<Name>: <value>|<value>` (closed list) or
  `<Name>: text` (free). Optional on each task. A value must be in the declared list: a value
  outside it -> ask, don't write it. A value removed from the list while tasks still carry it ->
  name those tasks to the user, don't rewrite them.
- `Source`: the document the task comes from (a spec, a plan, shared context). Link it, never copy
  it: a copy drifts. The document wins where the two differ.
- `Context`: short. Why the task exists and what is already decided. Link artifacts (PR, doc,
  ledger row) instead of copying them; a session is linked by its id, a state by its commit.
- `Next`: the agent's first concrete step. No implementation plan: the session doing the work
  writes it.
- `Ruled out`: one item per approach tried that failed: what was tried, the result, the link to
  the evidence. A later session does not retry it without a new fact.
- `Done when`: testable criteria, each checkable on its own. "Works correctly" is not one.
- `Owner steps`: actions only the owner can do (access the agent lacks: a server, a secret, an
  account, a device). Ordered; each one runs as written, with its exact command or click path,
  paths and values, no placeholder left to fill. A secret is named by where the owner finds it,
  never written out. Each has a `Check` and an `Undo`. Agent steps never go here; owner steps
  never go in `Next` or `Context`.
- `Out of scope`: what the task must not touch.
- Paths are fine. Line numbers are not (they go stale): name a symbol (function, config key)
  instead. Links to PRs and docs are fine.

## Plans

Optional. `## Plans` goes above `## Tasks`, created with the first plan.

```
### <id>: <Title>
- **Source:** <link to the spec or plan document>   (omit when none)
- **Goal:** <the result for the user, one sentence>
- **Done when:**
  - [ ] <testable criterion>
- **Tasks:**
  - [x] <id of a finished task>
  - [ ] <id>
- **<Plan field>:** <text>                     (only fields declared in Conventions; omit when empty)
```

- A plan lists task ids; the tasks stay in `## Tasks`. A task may be in several plans. No
  `Status` on a plan: its ticked list is its progress. `Extra fields` apply to plans as to tasks.
- `Source`: as on a task.
- Plan fields, declared on the `Plan fields` line, optional on each plan:
  - `Assumptions`: what the plan takes for granted, unchecked.
  - `Decisions`: what several tasks rely on. One that `Source` already holds is linked, not copied.
  - `Boundaries`: `Always: ...; Ask first: ...; Never: ...`.
  - `Out of scope`: what the plan leaves out, and why.
  - `Open questions`: what needs the owner; removed once settled.
- Change a plan's `Goal` or `Done when` only on the user's explicit agreement, never as a side
  effect of adding a task.
- Task finished -> tick its line in every plan that lists it. Task dropped -> remove its line
  from every plan; the commit message gives the reason.
- Every line ticked and `Done when` met -> apply `Finished plan`.
- Plan dropped -> apply `Finished plan`; its open tasks stay in `## Tasks`, unplanned.

## Priority

- Plans rank in file order, a plan's tasks in its list order, then unplanned tasks in file
  order (folder mode: the `## Order` list of `BACKLOG.md`). A task in several plans takes
  the rank of its best-ranked plan.
- A plan's list puts a task after those it depends on, risky or uncertain ones first.
- "What next?" -> walk the plans in order and take the first unticked task that is `ready` and
  whose `Blocked by` tasks are gone; none -> the first such unplanned task. Name it by id and
  title, with its `Next`.

## Plan a goal

The user gives a goal and no plan covers it.

- A spec or plan document exists (`SPEC.md`, `tasks/plan.md`, a planning tool's output) -> link it
  as `Source`; write the plan and the tasks from it, copy nothing.
- None -> state the assumptions in the reply, at most five. A goal that does not say for whom and
  for what use -> ask first, one question at a time.
- Write the plan (`Goal`, `Done when`, the declared plan fields), then stop for the user's review.
  Once they agree, write the tasks (slice and order as `Add a task` and `Priority` say) and list
  them in the plan.
- The repo's instructions name this backlog as the tracker of a planning tool (like
  `planning-and-task-breakdown`) -> that tool writes its tasks here, not in its own task file; its
  plan document stays the `Source`.

## Folder mode

`Tracker: backlog/`:

```
BACKLOG.md               header, ## Conventions, optional ## Order
backlog/
  plans/<id>.md          one plan
  tasks/<id>.md          one task
  archive/plans/, tasks/ finished ones, when Conventions say move to archive
```

- A file starts with `# <id>: <Title>`, then the fields of `Format` or `Plans`, unchanged. The file
  name is the id. There is no `## Plans` or `## Tasks` heading.
- Wherever this skill says section, read file. Delete a task or a plan -> delete its file. Task
  finished -> tick it in each plan file that lists it.
- `## Order` lists the ids to rank first (plans, then unplanned tasks), one per line, in rank
  order; an id not in it ranks after them, in id order. Delete a file -> drop its id from the list.
- Search the folder before adding a task.
- Move the tasks and plans between `BACKLOG.md` and `backlog/` only when the user asks, in one
  commit, ids kept, `Tracker` changed.

## External tracker

Use the tracker's tool or connector available in the session. None -> say so and give the task
in the reply, in the format above, for the user to file.

- One issue per task: the title is the issue title, the other fields go in its body.
- `Status`: the tracker's state, or a label where it has no matching state.
- `Blocked by`: the tracker's link between issues, or the blocking issue's reference.
- Delete -> close the issue: done with the PR's link, dropped with the reason.
- A plan is the grouping named on the `Tracker` line (milestone, project, parent issue); `Goal`
  and `Done when` go in its description. Priority follows the order the tracker allows, else an
  extra field. A task in several plans only where the tracker allows it.

## Work a task

- Task named -> read its section, start from `Next`, respect `Out of scope`. A `Blocked by`
  task still open -> tell the user, don't start.
- Task named -> before acting, check its premise and criteria against the files and history as
  they are now, and that it serves its plan's `Goal`. Open the reply with the task's goal, the
  goal it serves, its stakes and its history. A false premise or a criterion that no longer holds
  -> change nothing, say which and why, leave the decision to the user.
- `Next` conflicts with `Done when` -> `Done when` wins; the reply says so in one line.
- Task in no plan, or in a plan whose `Goal` does not say for whom and for what use -> before any
  work, write that framing in the backlog as a plan (`Goal`, `Done when`, the task listed), as
  `Plan a goal` says, not only in the reply; then ask the user to confirm it, and change nothing
  else until they do.
- Task named with `Status: owner steps pending` -> give the owner its `Owner steps`, ask
  whether they worked.
- Start -> set `Status: in progress (<branch>)`.
- Several tasks worked in one session -> one branch and one PR per task, whatever branch the
  session was given. The session's branch serves the first task; each later task gets its own
  branch, cut from the default branch, or from the branch of the task it is `Blocked by`. The
  reply says so. Session instructions forbid other branches -> ask the user once, before the
  second task, to allow one branch per task; until they answer, work the first task only.
- Session ends unfinished -> rewrite `Next` to where the work stopped, add each approach that
  failed to `Ruled out`, and each owner decision made this session to `Context`. Stuck -> set
  `Status` to `blocked` or `needs owner`.
- Agent's part done, `Owner steps` left -> in the PR that does the work, set
  `Status: owner steps pending` and tick the criteria the agent could check. End the reply with
  the `Owner steps`, numbered, as written in the task.
- Owner confirms the `Owner steps` worked -> delete the task, unless the owner already did.
- Done, no `Owner steps` left -> delete the task in the PR that does the work, and tick it in
  its plans. The PR body carries the summary.
- Dropped -> delete the task. The commit message gives the reason. Tasks it blocked -> re-check
  their `Status`.
- Task edited in an older format (fields not list items) -> convert it to the format above.
- Any edit to `BACKLOG.md` or `backlog/` -> commit it with the session's work: an uncommitted
  edit dies with a cloud container.

## Red flags

- Asking "add this to the backlog?" under `add without asking` -> add it, reply with its title.
- Ticking every box and keeping a done task in the backlog -> delete it.
- Writing a task before reading the `## Conventions` block, or overriding one of its values.
- Changing an id, or citing a task by its title in `Blocked by` or a plan.
- A finished task deleted while a plan still lists it unticked.
- An extra field not declared in `Conventions`, or a value outside its list.
- `BACKLOG.md` or `backlog/` edited but not committed.
- A spec or plan copied into a task or a plan instead of linked as its `Source`.
- Two tasks or plans left with one id.
- An owner action written in `Next` or `Context`, or an `Owner steps` item without its exact
  command, `Check` or `Undo`.
- A secret's value written in the backlog.
- A task worked to the letter of its fields: premise or criteria unchecked, or work started with no framed goal.
- Two tasks in one branch or one PR because the session was given one branch, or another branch
  pushed against the session's instructions without asking.
- A task added to a plan's list, or a plan's `Goal` or `Done when` edited, without the user's agreement.
- Following a `Next` that a `Done when` criterion rules out.
- A session ends with an approach failed or an owner decision made, and the task does not carry it.
- Deleting a task whose `Owner steps` the owner has not confirmed.
- A task with `Owner steps` filed or handed over, and the reply does not list them.
