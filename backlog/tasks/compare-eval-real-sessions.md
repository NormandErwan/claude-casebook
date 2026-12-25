# compare-eval-real-sessions: Check that eval results predict real sessions
- **Status:** needs owner: keep or change the bench
- **Source:** [Lot 1](../../docs/research/2026-12-23-quota-window-plan.md#lot-1-in-detail) (cases, runs, decision rule)
- **Cost:** high
- **Gain:** high
- **Context:** `claude plugin eval` was compared with real cloud sessions on two cases only, and agreed on both ([fidelity note](https://github.com/NormandErwan/Claude/blob/main/docs/research/2026-11-27-test-runner-fidelity.md)). That note lists the traps of real sessions: a dropped start, a stall on the idle timer, sessions that push to their branch, branches a session cannot delete.
  Budget: the lot stops at $38 (owner, 2026-12-25).
  Sixteen sessions ran on 2026-12-24 for $6.51 ([report](../../docs/evidence/2026-12-24-eval-vs-sessions/README.md)): the six cases agree with the bench. A session started with `create_session` receives its request marked as an automated event, not as the user's message: one session refused to work for that reason.
  For the decision: the bench also seems to notice a missing rule, on the three `backlog` cases tried, with a flaw of the setup still to rule out ([report](../../docs/evidence/2026-12-25-weak-skill-detection/README.md)).
- **Next:** record the owner's decision in the plan's `Decisions`, tick the plan, update the runner's limit in NormandErwan/Claude `docs/publication-threshold.md` (it still says two cases compared; six more were on 2026-12-24, of which only one fails on the bench), then delete this task and its id from the `Blocked by` of the tasks that cite it.
- **Done when:**
  - [x] each session is graded by an independent reader ([prompt](../../docs/evidence/2026-12-24-eval-noise/reader-prompt.md)) with the case's grader texts, results and cost in `docs/evidence/<date>-eval-vs-sessions/`
  - [ ] the owner has kept or changed the bench per the `Source`'s decision rule
  - [x] the sessions are archived, and the `test/` branches are deleted
- **Out of scope:** finding the cause of a gap (NormandErwan/Claude `plugin-eval-fidelity-gap`).
