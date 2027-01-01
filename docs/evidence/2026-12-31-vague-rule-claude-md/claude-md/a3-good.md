# Backlog

The backlog is work not done yet, one task each, written as a short handoff a fresh session can
start from alone. Plans group tasks around a goal. The root `BACKLOG.md` always holds the
conventions; tasks and plans live in it, in a `backlog/` folder it names (one file per plan or
task), or in an external tracker it names.

| Situation | Section |
|---|---|
| No `BACKLOG.md` | First use: read the section "First use: no `BACKLOG.md`" |
| `BACKLOG.md` without the `## Conventions` block, or missing lines | Conventions |
| Work deferred or found undone | Add a task, Ids |

## Conventions

Read the `## Conventions` block of `BACKLOG.md` first. Its values override these rules.

No `BACKLOG.md` -> before writing anything, read the section "First use: no `BACKLOG.md`".

The default block:

```
# Backlog

Work not done yet, one `###` section per plan or task.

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

- `move to BACKLOG-archive.md` -> wherever these rules say delete a task or a plan, move its
  section to the end of that file, and set a task's `Status` to `done (<PR>)` or
  `dropped: <reason>`. In folder mode, read file or `backlog/archive/` for section or
  `BACKLOG-archive.md`.
- `Owner steps: off` -> no `Owner steps` field or `owner steps pending` status; the rules naming
  them do not apply.
- `BACKLOG.md` without the block -> add the default block under its header, say so in one line.
  Block missing some lines -> add them with their defaults, say so in one line.

## Ids

Each task and plan gets an id when created, in the form the `Ids` line gives. `slug`, the default:
`<slug>`, 2-4 lowercase ASCII words from the title, joined by hyphens, like a git branch name
(`run-casebook-evals`).

- Unique among the tasks and plans. A slug collision -> add a word.
- An id never changes, even when the title does. `Blocked by` and a plan's `Tasks` cite ids.
- External tracker: the issue number is the id.

## Add a task

- Not for: a question, or an edit done in this session.
- Search the backlog (in folder mode, the folder) first. A matching task gets extended, not
  duplicated.
- Add it, reply with one line: its id and title. `proposed first` -> give title and `Next`, add it
  once the user agrees. Task has `Owner steps` -> the reply also gives them, numbered, as written.
- Add it outside any plan. It joins an existing plan only when the user agrees, and the reply
  names the plan's `Done when` criterion it serves. A task serving no criterion stays unplanned,
  or becomes a new plan proposed to the user.
- One task fits one PR. Larger work -> several tasks linked by `Blocked by`, and a plan when they
  share a goal.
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

| Field | Rule |
|---|---|
| Title | Imperative, unique in the backlog. It can change; the id stays. |
| `Blocked by` | Ids of the tasks that must be done first. An id no longer in the file (or a closed issue) means that task is done or dropped. |
| `Source` | The document the task comes from (a spec, a plan, shared context). Link it, never copy it: a copy drifts. The document wins where the two differ. |
| `Context` | Short: why the task exists, what is already decided. Link artifacts (PR, doc, ledger row) instead of copying them; a session is linked by its id, a state by its commit. |
| `Next` | The agent's first concrete step. No implementation plan: the session doing the work writes it. |
| `Ruled out` | One item per approach tried that failed: what was tried, the result, the link to the evidence. A later session does not retry it without a new fact. |
| `Done when` | Testable criteria, each checkable on its own. "Works correctly" is not one. |
| `Out of scope` | What the task must not touch. |

`Status` values:

| Value | Meaning |
|---|---|
| `ready` | Can start now. |
| `in progress (<branch>)` | A session works on it on that branch. |
| `blocked: <reason>` | Waits on something outside the backlog (time, access, an event). |
| `needs owner: <decision>` | Waits on a decision only the owner can make. |
| `owner steps pending` | The agent's part is done; waits on the owner running `Owner steps`. |

- Extra fields: declared in `Conventions` as `<Name>: <value>|<value>` (closed list) or
  `<Name>: text` (free). Optional on each task. A value outside the declared list -> ask, don't
  write it. A value removed from the list while tasks still carry it -> name those tasks to the
  user, don't rewrite them.
- `Owner steps`: actions only the owner can do (access the agent lacks: a server, a secret, an
  account, a device). Ordered; each runs as written, with its exact command or click path, paths
  and values, no placeholder left to fill. A secret is named by where the owner finds it, never
  written out. Each has a `Check` and an `Undo`. Agent steps never go here; owner steps never go
  in `Next` or `Context`.
- Paths are fine, and links to PRs and docs. Line numbers are not (they go stale): name a symbol
  (function, config key) instead.

## First use: no `BACKLOG.md`

Read when there is no `BACKLOG.md`, before writing anything. The default block is above,
`Conventions`.

- Ask the user each line of the default block, in one message, default first. Give the
  `Extra fields` example `Priority: P1|P2|P3, Area: docs|evals` and the `Ids` forms with one id
  each (`run-evals`, `T001`, `T001-run-evals`). "Defaults" or no preference -> defaults. Write only
  the chosen values, then the task.
- The repo's agent instructions (`CLAUDE.md`, `AGENTS.md`) name no tracker for a planning tool ->
  propose a line naming this backlog as the task list of planning tools such as
  `planning-and-task-breakdown`, so they do not write `tasks/todo.md` beside it. Add it only if
  the user agrees; the reply says whether it was added.

