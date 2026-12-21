# Backlog

Work not done yet, one file per plan or task under `backlog/`. Format and rules: the `backlog` skill.

## Conventions

- Tracker: backlog/ (one folder per plan: `backlog/<plan>/<plan>.md`, its tasks in `backlog/<plan>/<task>.md`; tasks in no plan in `backlog/_unplanned/`; a task in several plans lives in the folder of the first plan that lists it, the others cite its id)
- New tasks: add without asking
- Finished task: delete its section
- Finished plan: delete its section
- Owner steps: on
- Extra fields: Cost: low|medium|high (low: no eval run; medium: eval runs of about $3 or less; high: an A/B test, eval runs over $3 or an open-ended investigation), Gain: low|medium|high (high: a situation met often, or a rule or skill that acts in every session; medium: an occasional situation, one repository or one skill; low: a narrow case), Spent: text (see `Budget`), Objective: 1-ship-skills|2-make-visible|3-rules-in-casebook|4-rule-testing (plans only; defined in `## Objectives`)
- Ids: slug
- Plan fields: Decisions, Out of scope, Open questions
- Order: `## Order` lists the plans by `Objective` (1 first), then by their best-ranked `ready` task, a plan whose tasks block another plan's coming first; then the unplanned tasks. In a plan's `Tasks` list, a task comes after the tasks it is blocked by; Gain/Cost (low 1, medium 2, high 3) orders the rest, highest first; ties by higher Gain, then `ready` before other statuses, then the previous order. Recompute both when a task is added, finished or dropped.
- Budget: 75 % of the owner's weekly usage limit goes to this repository and NormandErwan/Claude. Each session asks the owner for the weekly gauge at its start and end, and adds to the task's `Spent`: `+<n> % weekly (<sessions> sessions, ~<minutes> min, ~<tool calls> tool calls); evals: <runs> runs (<cases> cases x <arms> arms x <repeats>), <model>, $<plugin eval total>`. The gauge counts everything run in the window, so a session run beside others says so.

## Objectives

Shared with NormandErwan/Claude, whose `BACKLOG.md` cites this section. In this order (owner, 2026-12-21):

1. `1-ship-skills`: deliver the skills and plugins of both repositories, each at a version whose evals pass, installable from the marketplace.
2. `2-make-visible`: make both repositories useful to people other than the owner: what each skill does, its evidence, how to install it.
3. `3-rules-in-casebook`: the owner's own rules (NormandErwan/Claude `CLAUDE.md`, its ledgers) follow the casebook method and live with its tools.
4. `4-rule-testing`: a rule change is tested at a cost the budget allows, and the test predicts real sessions.

## Order

backlog-meets-spec
reliable-eval-evidence
ship-casebook
write-skill-current-models
list-evaluated-plugins
make-visible
compare-agent-skills

Unplanned: first-maintenance-pass, check-release-plan-scope, backlog-slicing-from-incremental, cost-as-weekly-share
