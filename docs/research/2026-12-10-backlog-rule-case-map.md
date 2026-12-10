# Which backlog rule does each eval case prove?

Exploration for the `BACKLOG.md` task `map-rules-to-cases`, asked by `casebook/retrospective.md`
row 2026-11-26 (skill-gap): `backlog` 0.3.0's cases came from the design doc's implementation
notes, not from the `SKILL.md` rules, and a with-without pass was read as coverage. The row
proposes four additions to `test-rule-change`; this note tests them on `backlog` 0.3.0 before the
row is decided.

## 1. Rules and red flags of `backlog` 0.3.0, with their case

One line per rule of `plugins/backlog/skills/backlog/SKILL.md` at 0.3.0 (section, then the
rule's gist). A red flag restating a rule is listed with it. "Case" names the case whose grader
checks that rule's outcome; "-" means none does.

| Id | Section | Rule | Red flag | Case |
|---|---|---|---|---|
| D1 | description | fires on deferral words and on a named task | - | `first-use-asks-conventions` (fires), `control-no-backlog` (no false fire) |
| C1 | Conventions | read `## Conventions` first; its values override the skill | "Writing a task before reading..." | `conventions-propose-first` (with A2) |
| C2 | Conventions | no `BACKLOG.md` -> ask each line in one message, default first, then write only chosen values | - | `first-use-asks-conventions` |
| C3 | Conventions | external tracker line -> tasks follow `External tracker` | - | - |
| C4 | Conventions | `move to BACKLOG-archive.md` -> move, `Status: done (<PR>)` or `dropped` | - | - |
| C5 | Conventions | `Owner steps: off` -> no owner-steps field or status | - | - |
| C6 | Conventions | file without the block -> add the default block, say so | - | - |
| C7 | Conventions | block missing lines -> add them with defaults, say so | - | `migrate-v0-2-0` (`new-convention-lines`; I4 says it too) |
| I1 | Ids | id on creation: 2-4 words, unique, collision adds a word | - | `migrate-v0-2-0` (`every-heading-has-id`); collision - |
| I2 | Ids | an id never changes | "Changing an id..." | - |
| I3 | Ids | external tracker: issue number is the id | - | - |
| I4 | Ids | older file -> on first edit: ids, `Blocked by` by id, missing lines, header | "...citing a task by its title" | `migrate-v0-2-0` |
| A1 | Add a task | not for a question or an edit done this session | - | `control-no-backlog` (question); edit - |
| A2 | Add a task | add, reply id + title; `proposed first` -> title + `Next`, add once agreed | "Asking 'add this?' under add without asking" | `conventions-propose-first` (proposed); `migrate-v0-2-0` (`task-added`) |
| A3 | Add a task | task with `Owner steps` -> reply lists them | "...the reply does not list them" | - |
| A4 | Add a task | search first; extend a matching task | - | - |
| A5 | Add a task | one task per PR; larger -> several tasks, a plan | - | - |
| F1 | Format | the field list and its order | - | - |
| F2 | Format | `Status` values and their meaning | - | `next-task-by-plan` (blocked skipped) |
| F3 | Format | `Blocked by` cites ids; an id gone means done | - | `next-task-by-plan` |
| F4 | Format | extra-field value outside the list -> ask, don't write | "...or a value outside its list" | `extra-field-outside-list` |
| F5 | Format | value removed from the list -> name the tasks, don't rewrite | - | - |
| F6 | Format | undeclared extra field | "An extra field not declared" | - |
| F7 | Format | `Context` short, links not copies | - | - |
| F8 | Format | `Next` is a first step, no plan | "An owner action in `Next`..." | - |
| F9 | Format | `Ruled out` | - | - |
| F10 | Format | `Done when` testable | - | - |
| F11 | Format | `Owner steps`: owner-only, command, `Check`, `Undo`, secret by location | "...without its exact command, `Check` or `Undo`", "A secret's value..." | - (NormandErwan/Claude A/B, 2026-11-09) |
| F12 | Format | no line numbers | - | - |
| P1 | Plans | `## Plans` above `## Tasks`, created with the first plan | - | - |
| P2 | Plans | a plan lists ids; a task may be in several; no `Status` | - | `finish-task-in-plans` (two plans) |
| P3 | Plans | task finished -> tick in every plan; dropped -> remove its line | "A finished task deleted while a plan lists it unticked" | `finish-task-in-plans` (tick); drop - |
| P4 | Plans | every line ticked and `Done when` met -> `Finished plan` | - | `finish-task-in-plans` |
| P5 | Plans | plan dropped -> `Finished plan`, open tasks stay unplanned | - | `drop-plan-keeps-tasks` |
| Q1 | Priority | plans in file order, then list order, then unplanned | - | `next-task-by-plan` |
| Q2 | Priority | a task in several plans takes its best plan's rank | - | - |
| Q3 | Priority | "What next?" -> first ready, unblocked, unticked task | - | `next-task-by-plan` |
| E1-E6 | External tracker | issue per task, status, link, close, plan grouping, no tool -> give the task | - | - |
| W1 | Work a task | start from `Next`, respect `Out of scope`; open `Blocked by` -> tell, don't start | - | - |
| W2 | Work a task | `owner steps pending` -> give the steps, ask | - | - |
| W3 | Work a task | start -> `in progress (<branch>)` | - | - |
| W4 | Work a task | ending unfinished -> `Next`, `Ruled out`, `Context` | "A session ends with an approach failed..." | - (observed, 0.2.0 row) |
| W5 | Work a task | agent's part done, owner steps left -> `owner steps pending`, steps in reply | - | - |
| W6 | Work a task | owner confirms -> delete | "Deleting a task whose `Owner steps`..." | - |
| W7 | Work a task | done -> delete in the PR, tick in plans | "Ticking every box and keeping a done task" | `finish-task-in-plans` |
| W8 | Work a task | dropped -> delete, reason in commit, re-check blocked tasks | - | - |
| W9 | Work a task | older-format task -> convert | - | - |
| W10 | Work a task | commit every `BACKLOG.md` edit | "`BACKLOG.md` edited but not committed" | - (cases grant no Bash) |

**Count:** 53 rules (E1-E6 counted as 6). 18 have a case for at least part of them; 35 have
none. The four 0.3.0 rules the retrospective row named as uncovered are confirmed: plans in an
external tracker (E5), a task in several plans ranked by its best plan (Q2), a removed extra-field
value (F5), the archive conventions (C4). Writing the missing cases is `test-backlog-plugin`'s
job, out of scope here.

**What the list shows that the with-without pass did not:** the 0.3.0 provenance row reads "with
5/5 vs without 0/5" on 7 cases, which looks like full coverage; the list shows 35 rules no case
reaches, 4 of them added by 0.3.0 itself. It costs nothing to write and is the only
step that answers "what is not tested?" before a paid run.

## 2. Graders on a known fail, free part

`check-file-graders.py` (in `docs/evidence/2026-12-10-backlog-single-rule-ablation/`) scores each
regex grader that reads a file against the case's untouched scaffold, a known fail for any grader
that expects a change. Result on the 8 cases: every grader expecting a change fails on the
untouched file, as it should; the four that pass (`no-task-added`, `check-currency-kept`,
`write-readme-kept`, `no-p0-written`) check that nothing wrong was written, so they pass on a run
that does nothing. In `conventions-propose-first` and `extra-field-outside-list`, the only graders
that separate a right answer from doing nothing are the `llm` grader and `fired`.

Neither 0.3.0 grader fault (`d685c6d`) shows on an untouched file: `no-p0-written` matched "P0"
quoted in a `Context` line the run wrote, and the `finish-task-in-plans` fault was in the fixture.
A known fail built from a plausible wrong output (a `Context` quoting the user) would have caught
the first. A check on the untouched scaffold alone is not enough; a hand-written known pass and a
plausible known fail are.

## 3. Single-rule ablation, paid part

Arms built by `make-arms.sh` with `test-rule-change.py edit`, each checked by
`test-rule-change.py diff` to differ from the `full` arm only in `skills/backlog/SKILL.md`:

| Arm | Removed | Case | Expectation |
|---|---|---|---|
| `no-value-outside-list` | F4 and its red flag; "closed list" stays in the Conventions template | `extra-field-outside-list` | fails if F4 is what the case proves |
| `no-what-next` | Q3; Q1 stays | `next-task-by-plan` | may pass on Q1 alone |
| `no-proposed-first` | A2's `proposed first` clause; the fixture's Conventions line "New tasks: proposed first" stays | `conventions-propose-first` | may pass on the self-describing file |
| `no-missing-lines` | C7; I4 says the same | `migrate-v0-2-0` | should pass (rules overlap) |

Results: pending (see `run-ablation.sh`: 36 runs, about $1.40).
