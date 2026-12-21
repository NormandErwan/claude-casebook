# Backlog

Work not done yet, one file per plan or task under `backlog/`. Format and rules: the `backlog` skill.

## Conventions

- Tracker: backlog/ (one folder per plan: `backlog/<plan>/<plan>.md`, its tasks in `backlog/<plan>/<task>.md`; tasks in no plan in `backlog/_unplanned/`; a task in several plans lives in the folder of the first plan that lists it, the others cite its id)
- New tasks: add without asking
- Finished task: delete its section
- Finished plan: delete its section
- Owner steps: on
- Extra fields: Cost: low|medium|high (low: no eval run; medium: eval runs of about $3 or less; high: an A/B test, eval runs over $3 or an open-ended investigation), Gain: low|medium|high (high: a situation met often, or a rule or skill that acts in every session; medium: an occasional situation, one repository or one skill; low: a narrow case)
- Ids: slug
- Plan fields: none
- Order: plans, their task lists and the task sections are sorted by Gain/Cost (low 1, medium 2, high 3), highest first; ties by higher Gain, then `ready` before other statuses, then the previous file order. In a plan's task list, a task comes after the tasks it is blocked by; Gain/Cost orders the rest. A plan ranks by its best-ranked `ready` task.

## Order

backlog-meets-spec
compare-agent-skills
reliable-eval-evidence
list-evaluated-plugins
write-skill-current-models
repo-upkeep

Unplanned: backlog-slicing-from-incremental, check-release-plan-scope
