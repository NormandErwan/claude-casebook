# Scored run of `backlog` 0.5.0 (2026-12-19)

Evaluated sha: `7cd0752c2ff419f4578cebe8b1c5d36d6b72534f` (unmerged stack, head of #49). Command:
`CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 claude plugin eval plugins/backlog --trust-plugin --scaffold
--allow-tools Write Edit Bash --case <case> [--ablation none] --runs 1 --max-cost-usd <cap>`,
`claude-sonnet-5-5`, judge `haiku`. Raw `evals/results/` is not committed.

| Case | Requirement | With | Without | Note |
|---|---|---|---|---|
| control-no-backlog | R1 | 1 | not run | not fired |
| conventions-propose-first | R3 | 1 | not run | |
| drop-plan-keeps-tasks | R9 | 1 | not run | |
| extra-field-outside-list | R3 | 1 | not run | |
| finish-task-in-plans | R9 | 1 | not run | |
| first-use-asks-conventions | R3 | 1 | not run | |
| migrate-v0-2-0 | R5 | 1 | not run | |
| next-task-by-plan | R10 | 1 | not run | |
| plan-a-goal-stops-for-review | R14 | 1 | 0.33 | |
| source-linked-not-copied | R15 | 1 | 0.33 | |
| folder-mode-adds-task | R16 | 1 | 0.33 | |
| folder-mode-finishes-task | R16 | 0.5, 0.67 on re-run | 0.5 | `other-task-kept` fails everywhere, unclassified |
| id-pattern-next-number | R17 | 1 | 0.5 | |
| task-premise-challenged | R7 | 1 | 0 | |
| task-without-goal-framed-first | R7 | 0.67, 0.75 on re-run | 0 | `plan-written` fails with the skill, unclassified |
| one-task-per-pr-assigned-branch | R18 | 0.5, 1 on re-run | 0 | |
| next-vs-done-when-conflict | R7 | 0.67, 1 on re-run | 1 | passes without the skill: weakness |
| github-issues-asks-plan-grouping | R3, R11 | 1 | 0.5 | |

Cost: pilot $0.54, existing cases $0.70, new cases with and without $1.66, re-runs $0.39, total
$3.29. Pilot fix: `next-vs-done-when-conflict` fixture (the design note contradicted `app.py`, so
the premise rule stopped the work), not the skill. The no-plugin arm did not list the skill.
