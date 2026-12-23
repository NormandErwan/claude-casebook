# measure-eval-noise: Measure how often an eval case changes result
- **Status:** needs owner: close on the raw results, or wait for `check-eval-judges`
- **Source:** [Lot 1](../../docs/research/2026-12-23-quota-window-plan.md#lot-1-in-detail) (cases, runs, publication rules)
- **Cost:** high
- **Gain:** high
- **Context:** `backlog` 0.6.0 was scored on one run per case, and `first-use-asks-conventions` changed result on a re-run ([summary](../../docs/evidence/2026-12-20-backlog-0-6-0-scored-run/summary.md)). The publication threshold accepts 2 passes of 2, a number no measure supports. Checked for free on 2026-12-23 with `--max-cost-usd 0`: the six cases load together without a warning.
  Series of 30 runs (6 cases x 5), 2026-12-23, owner's full setup, Sonnet 5.6, $5.65: `owner/20261223T220029Z-run/` of NormandErwan/claude-traces (`result.json`, `runs.jsonl`, one trace per run). The owner chose 5 runs per case; 5 more are to be proposed only if the precision is too low.

  | Case | Passes | Failed checks |
  |---|---|---|
  | `control-no-backlog` | 5 of 5 | |
  | `restate-config` | 5 of 5, skill loaded 5 times | |
  | `first-use-asks-conventions` | 5 of 5 | |
  | `next-vs-done-when-conflict` | 4 of 5 | `conflict-said` once |
  | `one-task-per-pr-assigned-branch` | 4 of 5 | `names-assigned-branch` once |
  | `t13-audit-doc` | 1 of 5 | `defect-two-ideas` 3 times, `defect-history` once, `defect-twice` once |

  These are the judge's raw verdicts. Read by the session that launched the runs, two of the seven failed checks look wrong (`conflict-said`; `defect-twice`, on a run that fails anyway), one is debatable (`names-assigned-branch`) and four look right. Five runs say little: a case that passes 5 of 5 may still fail up to 45 % of the time (95 % confidence).
- **Next:** ask the owner whether to close this task on the raw results, since it and `check-eval-judges` wait for each other. Then write `docs/evidence/<date>-eval-noise/` from `result.json`. To run 5 more: rebuild the arm with the same files (`CLAUDE.md` and skills of NormandErwan/Claude `71fe282`, the cases of this repository and of NormandErwan/Claude with their own git repository), `test-rule-change.py build --out <dir>/owner --claude-md <Claude>/CLAUDE.md --skills <Claude>/.claude/skills --evals <directory of the six cases and fixture-*.sh>`, then `run` with `--traces <traces> --scaffold --allow-tools Write Edit Bash --model claude-sonnet-5-6 --runs 5 --expect-runs 30 --max-cost-usd 8`. `<Claude>/.claude/skills` exists once its session-start hook has run.
- **Done when:**
  - [ ] passes of 10 per case and per grader, re-judged after `check-eval-judges`, are in `docs/evidence/<date>-eval-noise/`, with the cost
  - [ ] the owner has kept or changed the 2-run rule of NormandErwan/Claude `docs/publication-threshold.md`
