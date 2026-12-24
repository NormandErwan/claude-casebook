# compare-skill-alone-setup: Compare eval results with the skill alone and with the owner's full setup
- **Status:** needs owner: approve the paid runs, about $3.20 to $4.10, at most $7.50, so a stop at $24 for the lot instead of $17
- **Blocked by:** check-eval-judges
- **Source:** [Changes to lot 1](../../docs/research/2026-12-23-quota-window-plan.md#changes-to-lot-1-proposed-and-not-yet-confirmed-by-the-owner)
- **Cost:** high
- **Gain:** high
- **Context:** publication evals load the tested skill alone, as another user would install it. The noise series loaded the owner's `CLAUDE.md` and 29 skills. Whether a result in one setup holds in the other is not measured. The full-setup half exists: the 60 runs of `measure-eval-noise`. The installed skills are the same files as the plugins' (compared 2026-12-24), so only the setup would change.
  Estimate: one run of each case costs $0.38 for five cases (Sonnet 5.5, skill alone, `costs.md` of NormandErwan/claude-traces), plus $0.15 to $0.30 for `t13-audit-doc`, a guess. The lot has cost $13.70, and the real sessions would add about $2.30.
  Five runs are enough to start: a case that really passes half the time passes 5 of 5 only 3 % of the time (computed). They do not detect a gap of 10 or 20 points.
- **Next:** build three arms with `test-rule-change.py build`, each with one skill, its cases and no `--claude-md`: `backlog` (4 cases), `prevent-drift` (`restate-config`), `write-documents` (`t13-audit-doc`). Pilot the 6 cases with the flags of the noise series: `--scaffold --allow-tools Write Edit Bash --model claude-sonnet-5-6`. Then `run` 5 per case. A case whose passes differ from the full setup's rate by 2 of 5 or more gets 5 more runs. If `check-eval-judges` changed a check or the judge, judge the 60 stored replies again the same way before comparing.
- **Done when:**
  - [ ] passes per case in both setups, judged with the same grader texts, are in `docs/evidence/`, with the cost
  - [ ] a case that differs by 5 passes of 10 or more is named; two such cases -> the owner has chosen which setup publication evals use
- **Out of scope:** Opus, and the no-skill arm.
