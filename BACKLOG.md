# Backlog

Work not done yet, one file per plan or task under `backlog/`. Format and rules: the `backlog` skill.

## Conventions

- Tracker: backlog/
- New tasks: add without asking
- Finished task: delete its section
- Finished plan: delete its section
- Owner steps: on
- Extra fields: Cost: low|medium|high (low: no eval run; medium: eval runs of about $3 or less; high: an A/B test, eval runs over $3 or an open-ended investigation), Gain: low|medium|high (high: a situation met often, or a rule or skill that acts in every session; medium: an occasional situation, one repository or one skill; low: a narrow case), Spent: text (see `Budget`), Purpose: text, Hypothesis: text (what the task expects to find, or why there is nothing to measure), Method: text (these three for the tasks of `sharpen-eval-bench`), Objective: 1-ship-skills|2-make-visible|3-rules-in-casebook|4-rule-testing (plans only; defined in `## Objectives`)
- Ids: slug
- Plan fields: Decisions, Out of scope, Open questions
- Order: `## Order` is a numbered list of links, every line starting with `1.` (GitHub numbers them), so a rank change moves one line. It lists the plans by `Objective` (1 first), then by their best-ranked `ready` task, a plan whose tasks block another plan's coming first; then the unplanned tasks. In a plan's `Tasks` list, a task comes after the tasks it is blocked by; Gain/Cost (low 1, medium 2, high 3) orders the rest, highest first; ties by higher Gain, then `ready` before other statuses, then the previous order. Recompute both when a task is added, finished or dropped.
- Budget: 75 % of the owner's weekly usage limit goes to this repository and NormandErwan/Claude. Each session asks the owner for the weekly gauge at its start and end, and adds to the task's `Spent`: `+<n> % weekly (<sessions> sessions, ~<minutes> min, ~<tool calls> tool calls); evals: <runs> runs (<cases> cases x <arms> arms x <repeats>), <model>, $<plugin eval total>`. The gauge counts everything run in the window, so a session run beside others says so.

## Objectives

Shared with NormandErwan/Claude, whose `BACKLOG.md` cites this section. In this order (owner, 2026-12-21):

1. `1-ship-skills`: deliver the skills and plugins of both repositories, each at a version whose evals pass, installable from the marketplace.
2. `2-make-visible`: make both repositories useful to people other than the owner: what each skill does, its evidence, how to install it.
3. `3-rules-in-casebook`: the owner's own rules (NormandErwan/Claude `CLAUDE.md`, its ledgers) follow the casebook method and live with its tools.
4. `4-rule-testing`: a rule change is tested at a cost the budget allows, and the test predicts real sessions.

## Order

1. [sharpen-eval-bench](backlog/plans/sharpen-eval-bench.md)
1. [backlog-meets-spec](backlog/plans/backlog-meets-spec.md)
1. [ship-casebook](backlog/plans/ship-casebook.md)
1. [reliable-eval-evidence](backlog/plans/reliable-eval-evidence.md)
1. [ship-write-prompt](backlog/plans/ship-write-prompt.md)
1. [write-skill-current-models](backlog/plans/write-skill-current-models.md)
1. [list-evaluated-plugins](backlog/plans/list-evaluated-plugins.md)
1. [make-visible](backlog/plans/make-visible.md)

Unplanned tasks:

1. [backlog-slicing-from-incremental](backlog/tasks/backlog-slicing-from-incremental.md)
1. [list-write-skill-rules](backlog/tasks/list-write-skill-rules.md)
1. [print-eval-estimate](backlog/tasks/print-eval-estimate.md)
1. [check-case-git-repository](backlog/tasks/check-case-git-repository.md)
1. [warn-checks-without-verdict](backlog/tasks/warn-checks-without-verdict.md)
1. [automate-changelogs](backlog/tasks/automate-changelogs.md)
1. [check-release-plan-scope](backlog/tasks/check-release-plan-scope.md)
1. [cite-pr-in-provenance](backlog/tasks/cite-pr-in-provenance.md)
1. [cost-as-weekly-share](backlog/tasks/cost-as-weekly-share.md)
1. [check-subagents-get-rules](backlog/tasks/check-subagents-get-rules.md)
1. [session-before-series](backlog/tasks/session-before-series.md)
1. [review-plan-branches](backlog/tasks/review-plan-branches.md)
1. [first-maintenance-pass](backlog/tasks/first-maintenance-pass.md)
1. [compare-vague-rule-claude-md](backlog/tasks/compare-vague-rule-claude-md.md)
1. [compare-skill-real-use](backlog/tasks/compare-skill-real-use.md)
1. [recheck-judge-new-replies](backlog/tasks/recheck-judge-new-replies.md)
1. [check-arm-name-before-pilot](backlog/tasks/check-arm-name-before-pilot.md)
1. [scan-ignore-message-ids](backlog/tasks/scan-ignore-message-ids.md)
1. [clarify-stacked-pr-check](backlog/tasks/clarify-stacked-pr-check.md)
1. [refuse-mixed-delivery](backlog/tasks/refuse-mixed-delivery.md)
