# trusted-eval-bench: Make eval results trustworthy before testing more skills
- **Objective:** 1-ship-skills
- **Source:** [plan for the extra usage window](../../docs/research/2026-12-23-quota-window-plan.md)
- **Goal:** the owner decides to publish or change a skill from eval results whose noise, judge errors and match with real sessions are known.
- **Done when:**
  - [x] the owner has chosen the number of runs per case from the measured noise
  - [ ] the owner has kept or changed the bench from its match with real sessions
- **Tasks:**
  - [x] pilot-trace-no-cost-cap
  - [x] guard-eval-runs
  - [x] store-eval-traces
  - [x] measure-eval-noise
  - [x] check-eval-judges
  - [ ] compare-eval-real-sessions
  - [x] guard-eval-compare-hook
- **Decisions:** owner, 2026-12-23: this lot runs before the other lots of the `Source`; the launch guards come before any paid run; full traces go to NormandErwan/claude-traces; the `Source` is no longer edited, changes go in this plan and its tasks. Owner, 2026-12-24: the lot stops at $17 instead of $15, so that the real sessions fit; `t13-audit-doc` stays in the set. The same day, the second setup is approved, which moves the stop to $24. Its result: no large gap on Sonnet, so publication evals still load the skill alone ([report](../../docs/evidence/2026-12-24-skill-alone-vs-full-setup/README.md)).
  Owner, 2026-12-24: 5 runs per case, 5 more after exactly one failure (NormandErwan/Claude `docs/publication-threshold.md`).
  Owner, 2026-12-24, after the first 12 real sessions: the lot stops at $27; four sessions are added, started by the owner; a case with four sessions disagrees when at least three contradict the bench. `restate-config` keeps its strict `rubric` text, and the reader's verdict stands (9 of 10). `claude -p` gets no launch guard for now. Opus waits for these four sessions.
  Owner, 2026-12-24, after those sessions: Opus runs are allowed and the stop is raised, to the $31 proposed. Then 5 runs on Opus with the skill alone are approved, which moves the stop to the $34 proposed with them.
  Owner, 2026-12-25: four of the six cases run without the skill, then the three `backlog` ones with the rule they target removed; the stop moves to $38. A FAIL of the judge stays provisional until an independent reader confirms it (NormandErwan/Claude `docs/publication-threshold.md`). Result: the three `backlog` cases fail 5 of 5 both ways, so the bench seems to notice a missing rule there (the agent could see the name of the removed rule, to be run again under a neutral one); `restate-config` does not separate clearly ([report](../../docs/evidence/2026-12-25-weak-skill-detection/README.md)).
- **Out of scope:** `pilot-trace-no-cost-cap` also serves `reliable-eval-evidence`, which cites it. Why `claude -p` differs from real sessions: NormandErwan/Claude `plugin-eval-fidelity-gap`.
- **Open questions:** whether to accept `t13-audit-doc` as a second known limit of `write-documents` 1.2.1. On Opus it passes 2 of 5 with the skill alone, as publication evals load it, and 1 of 5 with the full setup ([report](../../docs/evidence/2026-12-24-audit-case-on-opus/README.md)).
