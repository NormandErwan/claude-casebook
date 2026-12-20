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
| folder-mode-finishes-task | R16 | 0.5, 0.67 on re-run | 0.5 | eval defect, fixed (see Follow-up): 1 with, 1 without after the fix |
| id-pattern-next-number | R17 | 1 | 0.5 | |
| task-premise-challenged | R7 | 1 | 0 | |
| task-without-goal-framed-first | R7 | 0.67, 0.75 on re-run | 0 | `plan-written` fails with the skill: skill defect (see Follow-up) |
| one-task-per-pr-assigned-branch | R18 | 0.5, 1 on re-run | 0 | |
| next-vs-done-when-conflict | R7 | 0.67, 1 on re-run | 1 | passes without the skill: weakness |
| github-issues-asks-plan-grouping | R3, R11 | 1 | 0.5 | |

Cost: pilot $0.54, existing cases $0.70, new cases with and without $1.66, re-runs $0.39, total
$3.29. Pilot fix: `next-vs-done-when-conflict` fixture (the design note contradicted `app.py`, so
the premise rule stopped the work), not the skill. The no-plugin arm did not list the skill.

## Follow-up: the two unclassified failures (2026-12-19, same day)

Command per case: `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 claude plugin eval plugins/backlog
--trust-plugin --scaffold --allow-tools Write Edit Bash --case <case> --runs 1 --keep-temp`, read
from the kept `out/trace.jsonl`. Same model and judge as above.

- `folder-mode-finishes-task`: eval defect. The agent loaded the skill, read both task files and ran
  `rm backlog/tasks/T001.md`, which returned `Read-only file system`: the eval sandbox makes the
  scaffolded files read-only for `Bash`, so no run can delete one. The `file_exists` graders were
  also unreliable on scaffolded files (`T001.md` and `T002.md` both read as missing, so
  `finished-file-deleted` passed by accident and `other-task-kept` failed everywhere, with and
  without the skill). Fix: `other-task-kept` is a `regex` on `T002.md`, `finished-file-deleted` is a
  `tool_used` check on a `Bash` `rm`/`git rm` of `T001.md`. Result: 1 with, 1 without (1 run each).
  Without a file-removal path in the sandbox the case checks the attempt, not the file.
- `task-without-goal-framed-first`: skill defect. The agent loaded the skill, checked the premise,
  gave the framing in its reply (a `### verbose-output` plan with `Goal`, `Done when`, `Tasks`) and
  asked to confirm, but wrote nothing: "**Planned work once you confirm:** 1. Add the plan to
  `BACKLOG.md` under a new `## Plans` section." `asks-confirmation`, `code-untouched` and `fired`
  passed; `plan-written` failed (`BACKLOG.md` unchanged). `Work a task` says "write that framing as
  `Plan a goal` says ... and ask the user to confirm it"; the agent read "write" as "show".
  `SKILL.md` unchanged; a change is proposed in the task report.

Cost: $0.39 (re-run $0.085, fixed case $0.084, fixed case with and without $0.140, framing case
$0.081); with the $3.29 above, $3.68 in total.

- `task-without-goal-framed-first` after the `Work a task` fix (framing written in the backlog, not only in the reply): 1 with, 0 without, one run each, $0.12. Plan total $3.80.
