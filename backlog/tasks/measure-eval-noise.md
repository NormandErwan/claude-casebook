# measure-eval-noise: Measure how often an eval case changes result
- **Status:** needs owner: choose the number of runs per case
- **Source:** [Lot 1](../../docs/research/2026-12-23-quota-window-plan.md#lot-1-in-detail) (cases, runs, publication rules)
- **Cost:** high
- **Gain:** high
- **Context:** the publication threshold accepts 2 passes of 2, a number no measure supported. The 60 runs are done and re-judged: [report](../../docs/evidence/2026-12-24-eval-noise/README.md). The series and its pilots cost $13.70. `t13-audit-doc` was written for Opus with the skill alone; it fails here on Sonnet with the full setup. It fails with the skill alone too ([report](../../docs/evidence/2026-12-24-skill-alone-vs-full-setup/README.md)), so the model is the likely cause, not proved. The owner keeps the case (2026-12-24); do not reword the skill for it before a comparison with Opus.
- **Next:** ask the owner for the rule, from the table of the report. Recommended: 5 runs; 5 of 5 passes, 4 of 5 gets 5 more runs, of which at least 4 must pass. That is 5.8 to 7 runs per case on average for a true pass rate of 50 to 95 %, against 2 to 4 today. The two checks most often misjudged are fixed. Then write it in NormandErwan/Claude `docs/publication-threshold.md`.
- **Done when:**
  - [x] passes of 10 per case and per grader, re-judged after `check-eval-judges`, are in `docs/evidence/2026-12-24-eval-noise/`, with the cost
  - [ ] the owner has kept or changed the 2-run rule of NormandErwan/Claude `docs/publication-threshold.md`
