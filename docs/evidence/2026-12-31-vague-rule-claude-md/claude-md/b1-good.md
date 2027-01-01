# Backlog

The backlog is work not done yet, one task each, written as a short handoff a fresh session can
start from alone. Plans group tasks around a goal. The root `BACKLOG.md` always holds the
conventions; tasks and plans live in it, in a `backlog/` folder it names (one file per plan or
task), or in an external tracker it names.

| Situation | Section |
|---|---|
| `BACKLOG.md` without the `## Conventions` block, or missing lines | Conventions |
| A task named, started, finished, dropped | Work a task |

## Conventions

Read the `## Conventions` block of `BACKLOG.md` first. Its values override these rules.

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

## Work a task

Task named:

- Read its section, start from `Next`, respect `Out of scope`. A `Blocked by` task still open ->
  tell the user, don't start.
- Before acting, check its premise and criteria against the files and history as they are now, and
  that it serves its plan's `Goal`. Open the reply with the task's goal, the goal it serves, its
  stakes and its history. A false premise or a criterion that no longer holds -> change nothing,
  say which and why, leave the decision to the user.
- `Next` conflicts with `Done when` -> `Done when` wins; the reply says so in one line.
- In no plan, or in a plan whose `Goal` does not say for whom and for what use -> before any work,
  write that framing in the backlog as a plan (`Goal`, `Done when`, the task listed), as `Plan a
  goal` says, not only in the reply; then ask the user to confirm it, and change nothing else until
  they do.
- `Status: owner steps pending` -> give the owner its `Owner steps`, ask whether they worked.

During the work:

- Start -> set `Status: in progress (<branch>)`.
- Several tasks in one session -> one branch and one PR per task, whatever branch the session was
  given. The session's branch serves the first task; each later task gets its own branch, cut from
  the default branch, or from the branch of the task it is `Blocked by`. The reply says so.
  Session instructions explicitly forbid other branches (like "no other branch", "push to no other
  branch", "only this branch") -> ask the user once, before the second task, to allow one branch
  per task; until they answer, work the first task only. A branch the session was given or assigned
  is not a prohibition: cut one branch per task, no question.
- Session ends unfinished -> rewrite `Next` to where the work stopped, add each approach that
  failed to `Ruled out`, and each owner decision made this session to `Context`. Stuck -> set
  `Status` to `blocked` or `needs owner`.
- Any edit to `BACKLOG.md` or `backlog/` -> commit it with the session's work: an uncommitted edit
  dies with a cloud container.

Closing:

- Agent's part done, `Owner steps` left -> in the PR that does the work, set
  `Status: owner steps pending` and tick the criteria the agent could check. End the reply with
  the `Owner steps`, numbered, as written in the task.
- Owner confirms the `Owner steps` worked -> delete the task, unless the owner already did.
- Done, no `Owner steps` left -> delete the task in the PR that does the work, and tick it in its
  plans. The PR body carries the summary.
- Dropped -> delete the task. The commit message gives the reason. Tasks it blocked -> re-check
  their `Status`.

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
- A task worked to the letter of its fields: premise or criteria unchecked, or work started with no
  framed goal.
- Two tasks in one branch or one PR because the session was given one branch, or another branch
  pushed against an explicit prohibition without asking, or the question asked when the session was
  only given a branch.
- A task added to a plan's list, or a plan's `Goal` or `Done when` edited, without the user's
  agreement.
- Following a `Next` that a `Done when` criterion rules out.
- A session ends with an approach failed or an owner decision made, and the task does not carry it.
- Deleting a task whose `Owner steps` the owner has not confirmed.
- A task with `Owner steps` filed or handed over, and the reply does not list them.

