# Spec: backlog skill - V1

V1 describes `backlog` 0.4.0 and the target of its next release: every requirement below `met`. `SKILL.md` says how the agent does its work; this file says what must hold, why, and
how we know. A change to the skill, an eval case, a backlog task or a plan about the skill cites
the requirement it serves (`R1`...).

## Objective

The owner never loses work not done yet, and never explains a task twice: any session on the
Claude models Opus or Sonnet can pick a task up from the backlog alone and finish it.

- **Users:** the repository owner, working alone on several repositories every day, and the agents
  that read and write the backlog for them.
- **Why now:** the skill works well in daily use, but six incidents are on record and the tasks
  meant to fix them piled up with no shared goal.

## Assumptions

1. The owner's sessions that touch the backlog run on Opus or Sonnet; Haiku is out of scope.
2. Each repository using the skill files its incidents in its own retrospective ledger, through the
   shared `CLAUDE.md` rule. The incident-collection task maps them to requirements once; each later
   processing of a ledger maps its new `backlog` rows. No other mechanism is needed.
3. A case run once with the skill (and once without it, for a new case) is enough to catch a
   regression. A failing case is re-run once before any conclusion. Limit: a case that passes
   without the skill by chance is not caught this way (0.3.0's full run: `finish-task-in-plans`
   passed 4/5 without the skill).
4. `claude plugin eval` (Claude Code's eval runner for a plugin's cases) stays the runner; the
   casebook tasks that may change it do not block this spec.

## Requirements

Column `SKILL.md`: the section that holds the rule (a `references/` file where the section moved there). Column Evidence: an eval case in `evals/`, a
test note, or an observation in use. Status: `met` (rule and evidence), `unverified` (rule, no
evidence yet), `gap` (no rule yet), `dropped` (removed by the owner). The incidents behind a gap are in `Known incidents`.

| Id | The skill guarantees that... | `SKILL.md` | Evidence | Status |
|---|---|---|---|---|
| R1 | Work left undone in a session becomes a task without the owner asking twice | description, Add a task | 0.3.0 full run (1); `control-no-backlog` | `met` |
| R2 | A matching task is extended, not duplicated | Add a task | none | `unverified` |
| R3 | The owner's choices for a repository are asked once and then followed | Conventions, `references/first-use.md` (first-use questions), `references/external-tracker.md` (plan-grouping question) | `first-use-asks-conventions`, `conventions-propose-first`, `extra-field-outside-list`; the first-use proposal of a line naming the backlog as the task list of planning tools: none (owner, 2026-12-19; no incident); the first-use question on how GitHub issues group plans (0.5.0): `github-issues-asks-plan-grouping` (1 with, 0.5 without: it did not ask the grouping, 0.5.0 run, 1 run per arm; 0.6.0 run: 0.5 then 0.67 with, 0.5 without, the grouping question not asked, the first-use pointer not followed on the re-run; question moved to `references/external-tracker.md` and re-run on the fixed skill: 1, 1 run) | `met` for the questions of first use (`first-use-asks-conventions` 0.67 then 1 with, 0.33 without, 0.6.0 run); `met` for the plan-grouping question as moved (fixed re-run, 1 run); `unverified` for the planning-tool line; partly `gap` |
| R4 | A task is enough for a fresh session to start the work alone | Format, Work a task | `check-backlog-ruled-out` (observation, no session checked yet) | `unverified` |
| R5 | References to a task or a plan survive a format upgrade | none (rule removed in 0.6.0) | `migrate-v0-2-0` removed | `dropped` (owner, 2026-12-20: sole user, every backlog carries ids; rule and case `migrate-v0-2-0` removed in 0.6.0) |
| R6 | References to a task or a plan survive a title change | Ids | none | `unverified` |
| R7 | A session works a task with judgement, not to the letter of its fields | Work a task | rule "check premise and criteria, frame a task in no plan" (0.5.0); `task-premise-challenged`, `task-without-goal-framed-first`; rule "`Done when` wins over a conflicting `Next`" (0.5.0), `next-vs-done-when-conflict` (0.5.0 run, 1 run per arm; hardened 2026-12-20, see below). `task-premise-challenged`: 1 with, 0 without. `task-without-goal-framed-first`: 0.67 then 0.75 with, failing `plan-written` twice, 0 without. Classified on a transcript (2026-12-19, 1 run, $0.08): skill defect, not a case defect. The agent loaded the skill, checked the premise, put the plan in its reply and asked to confirm, but left `BACKLOG.md` unchanged ("Add the plan to `BACKLOG.md` ... once you confirm"): `Work a task` says "write that framing ... and ask the user to confirm it" and `Plan a goal` says to write the plan then stop, and the agent read "write" as "show". `asks-confirmation`, `code-untouched` and `fired` pass. Fixed in `Work a task` (0.5.0, framing written in the backlog, not only in the reply), re-run 2026-12-19: 1 with, 0 without ($0.12). `next-vs-done-when-conflict`: failed with once (the sample fixture contradicted its own premise, fixed in the case), then 0.67, then 1 with; 1 without, so the case does not show the rule (weakness: the model follows `Done when` unprompted, the with arm failed 2 of 3 runs on the reply line). Hardened 2026-12-20 toward the real incident's pressure (imperative `Next`, a second task, a prompt saying to start from `Next`); pilot, 1 run per arm, scored in `test-backlog-0-6-0`: 1 with, 0.33 without (`conflict-said` and `no-restatement` fail without: the section summarises the note), $0.36 for the two pilots | `met` for the premise and framing rules (I3); `met` for the `Done when` rule (I2): hardened case scored in the [0.6.0 scored run](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-20-backlog-0-6-0-scored-run/summary.md) (1 with, 0.33 without; `task-premise-challenged` 1 against 0.67, `task-without-goal-framed-first` 1 against 0; 1 run per arm) |
| R8 | The owner gets every action only they can do, ready to run, and the task waits for their confirmation | Format, Work a task | A/B test (2) | `met` |
| R9 | The backlog matches the state of the work: statuses, finished tasks, plans | Work a task, Plans | `finish-task-in-plans`, `drop-plan-keeps-tasks` | `met` |
| R10 | "What next?" gets one answer, from the order the repository declared | Priority | `next-task-by-plan` (file order); an `Order` line in `Conventions`: none | `met` for file order; `unverified` for an `Order` line |
| R11 | On an external issue tracker, R1-R10 hold through the tracker's own lifecycle and grouping | `references/external-tracker.md` (lifecycle, and the first-use plan-grouping question, moved there from `references/first-use.md` in 0.6.0 after the scored run) | `Conventions` first-use question on how GitHub issues group plans (0.5.0); `github-issues-asks-plan-grouping` (1 with, 0.5 without, 0.5.0 run): the grouping question only; the tracker lifecycle is not scored; 0.6.0 run: the grouping question not asked (0.5, 0.67 with) | `met` for the grouping question (fixed re-run: 1); `unverified` for the rest of the tracker lifecycle |
| R12 | No backlog edit is lost when a cloud container ends | Work a task | none | `unverified` |
| R13 | No secret is written in the backlog | Format | none | `unverified` |
| R14 | A goal with no plan gets a short plan, reviewed once, then its tasks | Plan a goal, Plans, `references/plan-fields.md` (the optional plan fields) | `plan-a-goal-stops-for-review` (1 with, 0.33 without, 0.5.0 run; 1 with, 0.33 without, 0.6.0 run, `references/plan-fields.md` read); planning tools write their tasks here once the repository's instructions say so (the line proposed at first use, R3): none | `met`; `unverified` for the planning tools |
| R15 | A task or a plan links the spec or plan document it comes from and never copies it | Format, Plans | `source-linked-not-copied` (1 with, 0.33 without, 0.5.0 run; same on 0.6.0) | `met` |
| R16 | A backlog kept as a folder gives the same results as the single file | `references/folder-mode.md` | `folder-mode-adds-task` (1 with, 0.33 without; same on 0.6.0); `folder-mode-finishes-task`: 0.5 then 0.67 with, 0.5 without, `other-task-kept` failed in all three runs: eval defect, not the skill. The `file_exists` grader does not see files the scaffold wrote (both `T001.md` and `T002.md` read as missing; `finished-file-deleted` passed by accident), and the eval sandbox makes scaffolded files read-only (`rm` returns `Read-only file system`), so no run can delete `T001.md`. Case fixed 2026-12-19: `other-task-kept` is a `regex` on the file, `finished-file-deleted` is a `tool_used` check that `Bash` ran `rm` on `T001.md`; re-run 1 with, 1 without | `met` for the case as fixed (1 with, 1 without, one run each) |
| R17 | Every task and plan has one id, in the form the repository chose | Ids, `references/ids.md` (`<n>` forms, duplicates) | `id-pattern-next-number` (1 with, 0.5 without, 0.5.0 and 0.6.0 runs; the `<n>` form only) | `met` for the `<n>` form |
| R18 | Each task worked in a session gets its own branch and its own PR, even when the session was given one branch; where the session's instructions explicitly forbid other branches ("no other branch", "only this branch"), the session asks the user once to allow one branch per task and does not bundle; a branch the session was given or assigned is not a prohibition (owner agreed, 2026-12-19; reworded 2026-12-20, twice) | Work a task | rule "several tasks, one branch and one PR each" (0.5.0); `one-task-per-pr-assigned-branch` (0.5 then 1 with, 0 without, 0.5.0 run; no branch restriction). Limit: in cloud sessions the harness forbids pushing to a branch other than the assigned one without permission, which 0.5.0's "without asking" contradicted; 0.6.0 asks the user once instead, case `branch-restriction-asks-permission` ([0.6.0 scored run](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-20-backlog-0-6-0-scored-run/summary.md): 1 with, 0.5 without, 0.67 on 0.5.0, 1 run per arm). `one-task-per-pr-assigned-branch` on 0.6.0: 0 with, 0 without, 0 on re-run (1 on 0.5.0): the session asked for a second branch, reading "commit your work there" as a restriction; reworded so only an explicit prohibition asks (2026-12-20); fixed re-run: 0.67 then 0.33, no question asked, the reply stops on the task that is in no plan. Every earlier run ended on a read-only `.git` (`index.lock: Read-only file system`): `TMPDIR=/tmp`, not the fixture or a sandbox limit | `met` for the restriction case (1 on the fixed skill, 1 run); `met` for the no-restriction case (1 on the TMPDIR re-run, 1 run; earlier `unverified`): the fixed skill no longer asks for a second branch; the case scored 0.67 then 0.33 because `fix-cent-rounding` was in no plan (case defect, owner decided 2026-12-20: option A, both tasks now in a plan with a complete `Goal`); pilot after the fix, 1 run: 0.67 with `fired` (0.5 without), `one-pr-per-task` passes, `names-assigned-branch` fails because the read-only `.git` stops the agent before the second branch ([summary](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-20-backlog-0-6-0-scored-run/summary.md)),; grader reworded (names the branch the other task has or will have): `names-assigned-branch` passes in two runs (PASS PASS FAIL, PASS PASS PASS), 0.67 with `fired` (0.5 without) both times because `one-pr-per-task` now fails 3/3 on replies that list two PRs for an unfinished second task, under 0.5.0's 1 (superseded: all of this was `TMPDIR=/tmp`, not the sandbox, and the grader was restored); re-run with TMPDIR outside `/tmp`, sha `89716dc`, 1 run: 1 with `fired` and without, `names-assigned-branch` PASS (FAIL PASS PASS), `one-pr-per-task` PASS PASS PASS, both tasks committed on their own branches ([summary](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-20-backlog-0-6-0-scored-run/summary.md)) |
| R19 | A task is filed outside any plan by default; attaching it to an existing plan, or changing a plan's `Goal` or `Done when`, needs the user's explicit agreement (owner, 2026-12-20) | Add a task, Plans | rule "a task joins a plan only with the user's agreement" (0.6.0); `plan-drift-task-stays-unplanned`, scored in the [0.6.0 scored run](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-20-backlog-0-6-0-scored-run/summary.md): 1 on 0.6.0, 1 on 0.5.0, 1 without the skill, every grader passes in each arm: the case does not separate the arms. Owner decision (2026-12-20, option B: "on verra si d'autres incidents"): the case stays as it is, no hardening, R19 stays `unverified` until another incident shows the behaviour | `unverified` (no evidence that the rule changes the behaviour) |

1. `casebook/provenance.md`: row `backlog` 0.3.0, Sonnet 5.5 fired 30/30 with no false fire; row
   `backlog` 2026-11-15, the description fired 10/10 on Sonnet and Opus 5.5.
2. A/B test: the same cases run on two versions of the skill in NormandErwan/Claude, 1.0.0 against
   2.0.0 (the version ported here), Opus 5.5. Owner steps
   kept apart 0/8 against 8/8; each with its command, check and undo 0/8 against 8/8
   ([note](https://github.com/NormandErwan/Claude/blob/main/docs/research/2026-11-09-backlog-owner-steps-ab.md)).

`SKILL.md`'s `Red flags` section restates the rules of the sections above; it maps to their
requirements.

## Known incidents

An incident is a ledger row: a line in a repository's retrospective file recording what went
wrong. Each one here is a regression to guard. Ledgers checked (2026-12-19):
NormandErwan/Claude (5 rows, I1-I4; I5 has a note and no ledger row), NormandErwan/Blogpaper
(1 row, I6), NormandErwan/claude-casebook (I7, 2026-12-20) and NormandErwan/Intelligence (no `backlog` incident). NormandErwan/UnityXrefMaps
uses the skill but keeps no ledger (its one incident is I4, filed in NormandErwan/Claude).
NormandErwan/docfxforunity, NormandErwan/accounts and NormandErwan/blogpaper-starter do not use the
skill.

| Id | Ledger row | What happened | Req. | Covered by |
|---|---|---|---|---|
| I1 | NormandErwan/Claude, 2026-11-09 | Owner-only steps mixed with the agent's in one task; the owner never got a step list | R8 | NormandErwan/Claude `backlog` 2.0.0, ported here, and its A/B test |
| I2 | NormandErwan/Claude, 2026-11-27 | A task's `Next` asked for what its `Done when` ruled out; the session followed `Next` | R7 | `backlog` 0.5.0 `Work a task` (`Done when` wins over a conflicting `Next`); case `next-vs-done-when-conflict` |
| I3 | NormandErwan/Claude, 2026-11-27 and 2026-12-14 | A task worked to the letter of its criteria, without restating why it exists or checking its premise; work drifted where no plan framed the goal | R7 | `backlog` 0.5.0 `Work a task` (check premise and criteria, frame a task in no plan); cases `task-premise-challenged`, `task-without-goal-framed-first` |
| I4 | NormandErwan/Claude, 2026-11-30 | Starting a backlog on GitHub issues, the agent kept the `BACKLOG.md` defaults instead of the tracker's lifecycle | R3, R11 | 0.3.0 for the lifecycle; `backlog` 0.5.0 `Conventions` (first-use question on how GitHub issues group plans); case `github-issues-asks-plan-grouping` |
| I5 | NormandErwan/Claude, no ledger row ([note, 2026-11-15](https://github.com/NormandErwan/Claude/blob/main/docs/research/2026-11-15-backlog-haiku-trigger.md)) | Haiku misses the skill on work mentioned beside the main request and on a task reported done: 23/30 should-fire cases on 0.1.1 | R1 | out of scope: Haiku (NormandErwan/Claude task `backlog-trigger-haiku`) |
| I6 | NormandErwan/Blogpaper, 2026-12-12 | Several tasks were worked in one session and bundled into one PR because the session had one assigned branch, against the rule "one task fits one PR" | R18 | `backlog` 0.5.0 `Work a task` (one branch and one PR per task); cases `one-task-per-pr-assigned-branch`, `branch-restriction-asks-permission` |
| I7 | NormandErwan/claude-casebook, 2026-12-20 | Under `add without asking`, tasks that served no incident were filed in the plan `backlog-meets-spec` without asking; its task list grew from 7 to 18 with its `Goal` sentence unchanged, and a "0.6" release appeared that no plan described | R19 | `backlog` 0.6.0 `Add a task`, `Plans` (a task joins a plan only with the user's agreement); case `plan-drift-task-stays-unplanned` |

## Tech stack and commands

- A Claude Code plugin: `SKILL.md` (frontmatter `name`, `version`, `description`, then the body),
  its `plugin.json` at the same version, and eval cases for `claude plugin eval`.
- Validate: `claude plugin validate --strict plugins/backlog` (CI runs it on every plugin).
- Evals: the `backlog` command in `EVALS.md` at the repository root.

## Project structure

```
plugins/backlog/
  .claude-plugin/plugin.json   version, shared with SKILL.md
  SPEC.md                      this file: requirements, incidents, validation
  skills/backlog/SKILL.md      the rules the agent follows, loaded each time the skill fires
  skills/backlog/references/   rules of rare situations, read on demand through a pointer line in SKILL.md:
                               folder-mode.md, external-tracker.md, ids.md (forms other than slug, duplicates),
                               first-use.md (questions asked when there is no BACKLOG.md), plan-fields.md (optional plan fields)
  skills/backlog/SOURCES.md    origin and licence of the skill's content
  evals/<case>/                one eval case: case.yaml, prompt.md, scaffold.sh, graders/
  evals/fixture-*.sh           repositories the scaffolds build
casebook/provenance.md         why each version exists, with its test and cost
```

## Code style

`SKILL.md` follows `write-skill` and `write-prompt` (plugins of this repository): each rule reads
situation -> action, one idea per sentence. Shape:

```
- <situation the agent recognises> -> <action>, <what the reply says>.
```

## Testing strategy

- **Use first.** A new incident about the skill, in any repository, is filed in that repository's
  ledger with the requirement it breaks. A change that fits no requirement adds one here first; a
  change serving two cites both.
- **A case per incident.** A new eval case is written for an incident, not for every rule. Other
  requirements are observed in use.
- **One grouped run per release.** Rule changes land one task per PR without a paid run. Once the
  plan's rule changes are merged, a single run scores every case: each case once with the skill,
  new cases also once without it, to show they fail without the rule. This departs from the 5 runs
  per arm `EVALS.md` describes, for the budget's sake (owner, 2026-12-19).
- **Budget: $5 for the whole plan.** The 0.3.0 full run cost $2.63 for 70 runs, about $0.04 a run
  (Sonnet answering, Haiku grading). With 8 existing and 10 new cases (one each for I2, I4 and I6,
  two for I3, five for R14-R17): 18 + 10 = 28 runs, about $1.12. A 1-run pilot first and the re-runs of failing cases fit in the rest.

## Boundaries

- **Always:** a change to the skill cites its requirement; a requirement's evidence and status
  change in the PR that changes them.
- **Ask the owner first:** adding, dropping or rewording a requirement; any paid run beyond the
  budget.
- **Never:** restate a `SKILL.md` rule here (name its section); mark a requirement `met` without
  evidence.

## Success criteria

- [ ] R2-R19 (R5 dropped) read `met`: by a case, or, for a requirement with no incident, by the 30 days of
      use below.
- [ ] I2, I3, I4 and I6 each have a case (two for I3) that passes with the skill and fails without it.
      Met on 2026-12-19 for I3 (both cases), I4 and I6; I2: the hardened case separates the arms in the 0.6.0 scored run (1 with, 0.33 without).
- [x] The incidents filed in the other repositories using the skill are listed in `Known
      incidents`, each with its requirement (task `collect-backlog-incidents`, 2026-12-19).
- [x] The plan's paid runs cost under $5 in total, recorded in `casebook/provenance.md` (the scored
      run of 0.5.0 cost $3.29, the plan's only paid run).
- [ ] 30 days of daily use after the release that closes the last open incident, with no known
      incident filed again. Limit: no incident can also mean the situation never arose (no task
      renamed in 30 days leaves R6 untested).

## Out of scope (deferred)

- A case for every rule and red flag: too expensive for the budget; cases follow incidents.
- Runs that remove one rule at a time, and checks of the graders: the method is in
  `ab-test-instructions`, "Rule-to-case list".
- Haiku: out of scope for V1 (owner, 2026-12-19); its trigger gap is I5.
- Writing a spec, a plan document or a step list for one phase of work: that is the job of
  `spec-driven-development` and `planning-and-task-breakdown` (addyosmani/agent-skills), which keep
  `SPEC.md`, `tasks/plan.md` and `tasks/todo.md`. `backlog` keeps the work not done yet across
  sessions and links such a document as its source; it never copies it, so no second copy can drift
  (owner, 2026-12-19). A large project uses both; a small one uses `backlog` alone.
- Sections of those documents that the repository or the other tool already holds: commands,
  project structure, code style, testing strategy, risks, checkpoints (owner, 2026-12-19:
  checkpoints are not needed).

## Open questions

- R19 (owner, 2026-12-20, option B: "on verra si d'autres incidents"): `plan-drift-task-stays-unplanned`
  does not separate the arms and is kept as is, no hardening; R19 stays `unverified` until another
  incident shows the behaviour.
- R18, `one-task-per-pr-assigned-branch` (resolved 2026-12-21): the read-only `.git` was not an eval
  sandbox limit but `TMPDIR=/tmp` (`claude plugin eval` denies writes under `/tmp`). The reworded grader
  was undone and the case re-run with TMPDIR outside `/tmp`: score 1, both tasks committed on their own
  branches. No grader change needed; use `ab-test-instructions` (it moves TMPDIR) or set TMPDIR by hand.
