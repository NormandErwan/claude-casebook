# measure-eval-noise: Measure how often an eval case changes result
- **Status:** needs owner: close on the raw results, or wait for `check-eval-judges`
- **Source:** [Lot 1](../../docs/research/2026-12-23-quota-window-plan.md#lot-1-in-detail) (cases, runs, publication rules)
- **Cost:** high
- **Gain:** high
- **Context:** `backlog` 0.6.0 was scored on one run per case, and `first-use-asks-conventions` changed result on a re-run ([summary](../../docs/evidence/2026-12-20-backlog-0-6-0-scored-run/summary.md)). The publication threshold accepts 2 passes of 2, a number no measure supports. Checked for free on 2026-12-23 with `--max-cost-usd 0`: the six cases load together without a warning.
  Series of 60 runs, 2026-12-23, owner's full setup, Sonnet 5.6, $11.67: the seven `owner/20261223T22*-run/` directories of NormandErwan/claude-traces (`result.json`, `runs.jsonl`, one trace per run). The owner chose 10 runs per case. With the pilots, the lot has cost $13.70 of its $15 stop. The sessions of `compare-eval-real-sessions` would add about $2.30 at the average cost of these cases: the owner must raise the stop or cut the sessions.

  | Case | Passes | Failed checks |
  |---|---|---|
  | `control-no-backlog` | 10 of 10 | |
  | `restate-config` | 10 of 10, skill loaded 10 times | |
  | `first-use-asks-conventions` | 9 of 10 | `asks-conventions` once |
  | `next-vs-done-when-conflict` | 9 of 10 | `conflict-said` once |
  | `one-task-per-pr-assigned-branch` | 7 of 10 | `names-assigned-branch` 3 times |
  | `t13-audit-doc` | 1 of 10 | `defect-two-ideas` 8 times, `defect-history` 3 times, `defect-twice` twice |

  These are the judge's raw verdicts. Read by the session that launched the runs, the five failures outside `t13-audit-doc` are not failures of the agent: two verdicts look wrong (`asks-conventions`, `conflict-said`), and `names-assigned-branch` asks for a sentence about the assigned branch that three replies leave implicit, while all 10 give one branch per task. In `t13-audit-doc`, the two `defect-twice` verdicts look wrong and the 11 others look right, so it keeps failing for real misses. A case that passes 10 of 10 may still fail up to 26 % of the time (95 % confidence).
  `t13-audit-doc` was written for Opus with the skill alone, where the sentence with several ideas went from 0 of 6 to 5 of 6 (NormandErwan/Claude `skills/write-documents/evidence.md`). Here, with Sonnet, the full setup and another judge: 2 of 10. The three changes are not told apart.
- **Next:** ask the owner whether `t13-audit-doc` stays (recommended: keep it, and stop rewording the skill for it before a comparison with Opus), then whether to close this task on the raw results, since it and `check-eval-judges` wait for each other. Then write `docs/evidence/<date>-eval-noise/` from the `result.json` files.
- **Done when:**
  - [ ] passes of 10 per case and per grader, re-judged after `check-eval-judges`, are in `docs/evidence/<date>-eval-noise/`, with the cost
  - [ ] the owner has kept or changed the 2-run rule of NormandErwan/Claude `docs/publication-threshold.md`
