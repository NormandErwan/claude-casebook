# measure-eval-noise: Measure how often an eval case changes result
- **Status:** needs owner: a budget for the series, since the first pilot cost three times the estimate
- **Source:** [Lot 1](../../docs/research/2026-12-23-quota-window-plan.md#lot-1-in-detail) (cases, runs, publication rules)
- **Cost:** high
- **Gain:** high
- **Context:** `backlog` 0.6.0 was scored on one run per case, and `first-use-asks-conventions` changed result on a re-run ([summary](../../docs/evidence/2026-12-20-backlog-0-6-0-scored-run/summary.md)). The publication threshold accepts 2 passes of 2, a number no measure supports. Checked for free on 2026-12-23 with `--max-cost-usd 0`: the six cases load together without a warning.
  First real pilot, 2026-12-23, owner's full setup, Sonnet 5.6: `next-vs-done-when-conflict` passed for $0.29, where the plan counted $0.09; at that price 60 runs cost about $17, over the $10 cap of `Next` and the $15 stop of the lot. One of the judge's three votes was FAIL on that passing reply. The kept files had no git history, although the agent had committed: read commits in the trace.
- **Next:** `<Claude>` is a clone of NormandErwan/Claude whose session-start hook has run (it creates `.claude/skills`), and `<traces>` a clone of NormandErwan/claude-traces. `t13-audit-doc` is in `<Claude>/skills/write-documents/evals/`, the five others in this repository's `plugins/`. Put the six cases of the `Source` and `plugins/backlog/evals/fixture-*.sh` in one directory outside the repositories, then `test-rule-change.py build --out <dir>/owner --claude-md <Claude>/CLAUDE.md --skills <Claude>/.claude/skills --evals <that directory>`. Then `preflight` each case with `--traces <traces> --scaffold --allow-tools Write Edit Bash --model claude-sonnet-5-6`. Then `run` with the same flags, `--runs 10`, `--expect-runs 60` and `--max-cost-usd 10`.
- **Done when:**
  - [ ] passes of 10 per case and per grader, re-judged after `check-eval-judges`, are in `docs/evidence/<date>-eval-noise/`, with the cost
  - [ ] the owner has kept or changed the 2-run rule of NormandErwan/Claude `docs/publication-threshold.md`
