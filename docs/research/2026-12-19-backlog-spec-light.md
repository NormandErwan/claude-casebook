# Backlog: a light plan, a source link, a folder, the form of an id

Design for `backlog` 0.4.0, settled with the owner on 2026-12-19 in
`session_01RGXu8b8nwoFDbxEGABXzjw`, starting from 0.3.0. Evidence for the new rules: none yet; each
requirement stays `unverified` in `plugins/backlog/SPEC.md` until used.

## Need

The owner ran a large project with two skills of addyosmani/agent-skills
(`spec-driven-development`, `planning-and-task-breakdown`) and `backlog`: a spec first, a plan,
macro tasks filed in `backlog`, then each macro task planned again and finished by the agent. It
worked, but for a project of a few days that chain is too heavy. The need is `backlog` alone, with
a plan light enough for a small project and still able to frame its tasks.

## What was read (2026-12-19)

- `spec-driven-development`: spec template (objective, commands, project structure, code style,
  testing strategy, boundaries always / ask first / never, success criteria, out of scope, open
  questions); one review stop per phase.
- `planning-and-task-breakdown`: task template (acceptance criteria, verification, dependencies,
  files, size XS to XL), vertical slicing, checkpoints every 2-3 tasks, risky tasks first,
  `tasks/plan.md` and `tasks/todo.md`, or one tracker item per task when the repository's
  instructions designate a tracker.

## Decisions

| Topic | Kept | Ruled out, and why |
|---|---|---|
| Relation to agent-skills | Two jobs. agent-skills writes the spec and the plan document; `backlog` keeps the work not done yet and links the document as `Source`. With both, `BACKLOG.md` is the tracker the planning skill writes to | A plan format copied into `backlog`: two sources of truth, the copy drifts. `backlog` alone replacing agent-skills: no spec phase |
| Sections of a spec or plan | Optional plan fields, all off by default: `Assumptions`, `Decisions`, `Boundaries`, `Out of scope`, `Open questions`; `Extra fields` also apply to plans | Commands, structure, code style, testing strategy: the repository and its `CLAUDE.md` hold them. Risks table: goes in `Open questions`. Checkpoints (owner: not needed) |
| Task fields | Unchanged, plus `Source` | `Verify`, `Files`, `Size`: `Done when` carries the check, paths go stale, "one task fits one PR" replaces size. `Plans:` on a task: a link kept in two places |
| Rules taken | Slice by result; split a task with "and", more than one session or more than three criteria; risky tasks first in a plan's list; `Plan a goal`: assumptions, plan, one review stop, then tasks | Review stops after each phase: the owner found the chain heavy |
| Defaults | Every new element is off or empty by default | Most elements on by default: heavier than the 0.3.0 default of `none`, which refused to impose the owner's choices |
| Folder mode | `BACKLOG.md` always keeps the Conventions (and an optional `## Order`); `backlog/plans/<id>.md`, `backlog/tasks/<id>.md`, `backlog/archive/`; the file name is the id; the switch happens only on the user's request; order from an optional `## Order` list in `BACKLOG.md` (ids not listed rank after, in id order) | An automatic conversion; YAML front matter instead of the field list; a `backlog/README.md` for the Conventions (owner: always a `BACKLOG.md`) |
| Form of an id | A line `Ids`: `slug` (default), `number`, `number-slug`, or a pattern with `<n>` and `<slug>`; a number is `T` (task) or `P` (plan) and 3 digits, each kind counted apart, read at the `<n>` position only; two branches taking one number or one slug: the later one gets a new id of its form | Numbers only, as in 0.3.0's research (two branches take the same number): the owner chose to allow them and accept the renumbering |
| First use | Eight lines asked in one message, with an example for `Extra fields` and for `Ids` (owner, 2026-12-19): the form of an id cannot be corrected after the first task | Six asked and two written with their defaults: the first task would take a slug id the owner may not want. Seven asked (`Ids` only): the owner chose all eight |

## Not done here

- No paid run. Five cases (R14-R17) are written and load-checked at no cost; the grouped run of `test-backlog-plugin` scores them.
- The description is unchanged, so no trigger test was run; `folder-mode-finishes-task` shows whether it loads the skill in a `backlog/` repository.
