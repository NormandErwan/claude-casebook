# Spec: backlog skill - V1

V1 describes `backlog` 0.3.0 and the target of its next release: every requirement below `met`,
Haiku aside. `SKILL.md` says how the agent does its work; this file says what must hold, why, and
how we know. A change to the skill, an eval case, a backlog task or a plan about the skill cites
the requirement it serves (`R1`...).

## Objective

The owner never loses work not done yet, and never explains a task twice: any session, on any
Claude model the owner uses, can pick a task up from the backlog alone and finish it.

- **Users:** the repository owner, working alone on several repositories every day, and the agents
  that read and write the backlog for them.
- **Why now:** the skill works well in daily use, but six incidents are on record and the tasks
  meant to fix them piled up with no shared goal.

## Assumptions

1. The owner's sessions run on the Claude models Opus and Sonnet daily, Haiku sometimes.
2. Each repository using the skill files its incidents in its own retrospective ledger, so use is
   observable from those ledgers.
3. A case scored once per arm is enough to catch a regression on a rule that has an incident;
   variance is accepted for the budget's sake.
4. `claude plugin eval` (Claude Code's eval runner for a plugin's cases) stays the runner; the
   casebook tasks that may change it do not block this spec.

## Requirements

Column `SKILL.md`: the section that holds the rule. Column Evidence: an eval case in `evals/`, a
test note, or an observation in use. Status: `met` (rule and evidence), `unverified` (rule, no
evidence yet), `gap` (no rule yet); incident ids point to `Known incidents`.

| Id | The skill guarantees that... | `SKILL.md` | Evidence | Status |
|---|---|---|---|---|
| R1 | Work left undone in a session becomes a task without the owner asking twice | description, Add a task | 0.3.0 full run (1); `control-no-backlog` | `met` on Opus and Sonnet; Haiku `gap` (I5) |
| R2 | A matching task is extended, not duplicated | Add a task | none | `unverified` |
| R3 | The owner's choices for a repository are asked once and then followed | Conventions | `first-use-asks-conventions`, `conventions-propose-first`, `extra-field-outside-list` | `met`; `gap` (I4, I6) |
| R4 | A task is enough for a fresh session to start the work alone | Format, Work a task | `check-backlog-ruled-out` (observation, no session checked yet) | `unverified` |
| R5 | References to a task or a plan survive a format upgrade | Ids | `migrate-v0-2-0` | `met` |
| R6 | References to a task or a plan survive a title change | Ids | none | `unverified` |
| R7 | A session works a task with judgement, not to the letter of its fields | Work a task | none | `gap` (I2, I3) |
| R8 | The owner gets every action only they can do, ready to run, and the task waits for their confirmation | Format, Work a task | A/B test (2) | `met` (I1) |
| R9 | The backlog matches the state of the work: statuses, finished tasks, plans | Work a task, Plans | `finish-task-in-plans`, `drop-plan-keeps-tasks` | `met` |
| R10 | "What next?" gets one answer, from the order the repository declared | Priority | `next-task-by-plan` (file order only) | `met`; `gap` (I6) |
| R11 | On an external issue tracker, R1-R10 hold through the tracker's own lifecycle and grouping | External tracker | none | `unverified`; `gap` (I4) |
| R12 | No backlog edit is lost when a cloud container ends | Work a task | none | `unverified` |
| R13 | No secret is written in the backlog | Format | none | `unverified` |

1. `casebook/provenance.md`, row `backlog` 0.3.0: Sonnet 5.5 fired 30/30 with no false fire.
   Opus and Sonnet fire reliably and Haiku does not, per I5's note.
2. A/B test: the same cases run on two skill versions, 1.0.0 against 2.0.0, Opus 5.5. Owner steps
   kept apart 0/8 against 8/8; each with its command, check and undo 0/8 against 8/8
   ([note](https://github.com/NormandErwan/Claude/blob/main/docs/research/2026-11-09-backlog-owner-steps-ab.md)).

`SKILL.md`'s `Red flags` section restates the rules of the sections above; it maps to their
requirements.

## Known incidents

An incident is a ledger row: a line in a repository's retrospective file recording what went
wrong. Each one here is a regression to guard.

| Id | Ledger row | What happened | Req. | Covered by |
|---|---|---|---|---|
| I1 | NormandErwan/Claude, 2026-11-09 | Owner-only steps mixed with the agent's in one task; the owner never got a step list | R8 | 2.0.0 and its A/B test |
| I2 | NormandErwan/Claude, 2026-11-27 | A task's `Next` asked for what its `Done when` ruled out; the session followed `Next` | R7 | task `backlog-next-vs-done-when` |
| I3 | NormandErwan/Claude, 2026-11-27 and 2026-12-14 | A task worked to the letter of its criteria, without restating why it exists or checking its premise; work drifted where no plan framed the goal | R7 | task `backlog-task-critical-review` |
| I4 | NormandErwan/Claude, 2026-11-30 | Starting a backlog on GitHub issues, the agent kept the `BACKLOG.md` defaults instead of the tracker's lifecycle | R3, R11 | 0.3.0 for the lifecycle; task `backlog-tracker-plan-question` for how plans are grouped |
| I5 | NormandErwan/Claude, 2026-11-15 ([note](https://github.com/NormandErwan/Claude/blob/main/docs/research/2026-11-15-backlog-haiku-trigger.md)) | Haiku misses the skill on work mentioned beside the main request and on a task reported done: 23/30 should-fire cases on 0.1.1 | R1 | NormandErwan/Claude task `backlog-trigger-haiku`, outside this plan's budget |
| I6 | none; owner, 2026-12-17 (casebook PR #33, NormandErwan/Claude PR #191) | Both repositories sort their backlog by Gain over Cost, through extra fields and an `Order` line the skill does not know | R3, R10 | task `backlog-order-convention` |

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
  skills/backlog/SKILL.md      the rules the agent follows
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
  new cases also once without it, to show they fail without the rule.
- **Budget: $5 for the whole plan.** The 0.3.0 full run cost $2.63 for 70 runs, about $0.04 a run
  (Sonnet answering, Haiku grading). With 8 existing and 4 new cases: 12 + 4 = 16 runs, about
  $0.60. A 1-run pilot first and a re-run after a fix fit in the rest.

## Boundaries

- **Always:** a change to the skill cites its requirement; a requirement's evidence and status
  change in the PR that changes them.
- **Ask the owner first:** adding, dropping or rewording a requirement; any paid run beyond the
  budget.
- **Never:** restate a `SKILL.md` rule here (name its section); mark a requirement `met` without
  evidence.

## Success criteria

- [ ] R2-R13 read `met`: by a case, or, for a requirement with no incident, by the 30 days of
      use below.
- [ ] I2, I3, I4 and I6 each have a case that passes with the skill and fails without it.
- [ ] The incidents filed in the other repositories using the skill are listed in `Known
      incidents`, each with its requirement.
- [ ] The plan's paid runs cost under $5 in total, recorded in `casebook/provenance.md`.
- [ ] 30 days of daily use after the release that closes the last open incident, with no known
      incident filed again.

## Out of scope (deferred)

- A case for every rule and red flag (the goal of the `backlog-tested` plan, which this spec's
  plan replaces): too expensive for the budget.
- Runs that remove one rule at a time, and checks of the graders: casebook-wide work in
  `map-rules-to-cases`.
- Haiku trigger reliability (R1, I5): its own task, an A/B test outside this budget.

## Open questions

1. A later change to a requirement: edit this file in the PR that changes the rule (current
   `Boundaries`), or write a separate delta spec, `SPEC-<change>.md`, folded in once shipped?
