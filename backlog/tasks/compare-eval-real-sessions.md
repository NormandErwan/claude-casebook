# compare-eval-real-sessions: Check that eval results predict real sessions
- **Status:** needs owner: the budget for four more sessions (about $2.10, $1.00 left), who starts them, and how to conclude from four sessions of one case
- **Source:** [Lot 1](../../docs/research/2026-12-23-quota-window-plan.md#lot-1-in-detail) (cases, runs, decision rule)
- **Cost:** high
- **Gain:** high
- **Context:** `claude plugin eval` was compared with real cloud sessions on two cases only, and agreed on both ([fidelity note](https://github.com/NormandErwan/Claude/blob/main/docs/research/2026-11-27-test-runner-fidelity.md)). That note lists the traps of real sessions: a dropped start, a stall on the idle timer, sessions that push to their branch, branches a session cannot delete.
  Budget: the lot stops at $24 (owner, 2026-12-24).
  Twelve sessions ran on 2026-12-24 for $4.24 ([report](../../docs/evidence/2026-12-24-eval-vs-sessions/README.md)): four cases agree with the bench, and `first-use-asks-conventions` and `t13-audit-doc` are split. $23.00 of the $24 is spent. A session started with `create_session` receives its request marked as an automated event, not as the user's message: one session refused to work for that reason.
- **Next:** run two more sessions of each split case, on new branches made like the first ones, then grade them with the same reader and apply the rule. Prefer sessions the owner starts by hand, which carry no such mark.
- **Done when:**
  - [ ] each session is graded by an independent reader ([prompt](../../docs/evidence/2026-12-24-eval-noise/reader-prompt.md)) with the case's grader texts, results and cost in `docs/evidence/<date>-eval-vs-sessions/`
  - [ ] the owner has kept or changed the bench per the `Source`'s decision rule
  - [ ] the sessions are archived, and the `test/` branches are listed for the owner to delete
- **Out of scope:** finding the cause of a gap (NormandErwan/Claude `plugin-eval-fidelity-gap`).
