# compare-eval-real-sessions: Check that eval results predict real sessions
- **Status:** ready
- **Blocked by:** measure-eval-noise
- **Source:** [Lot 1](../../docs/research/2026-12-23-quota-window-plan.md#lot-1-in-detail) (cases, runs, decision rule)
- **Cost:** high
- **Gain:** high
- **Context:** `claude plugin eval` was compared with real cloud sessions on two cases only, and agreed on both ([fidelity note](https://github.com/NormandErwan/Claude/blob/main/docs/research/2026-11-27-test-runner-fidelity.md)). That note lists the traps of real sessions: a dropped start, a stall on the idle timer, sessions that push to their branch, branches a session cannot delete.
  Budget: the lot stops at $17 (owner, 2026-12-24), of which $13.70 is spent. The 12 sessions are estimated at $2.30, the average cost of these cases in the noise series.
- **Next:** push one `test/` branch per session (a second session on the same branch would see the first one's work), each holding the case's workspace, the owner's `CLAUDE.md` in `.claude/` and the skills installer as its only hook. `one-task-per-pr-assigned-branch` names the branch `session/assigned-work` in its prompt: create it in the workspace. Start one session with `create_session` and `model` set to Sonnet 5.6, and read it before starting the others.
- **Done when:**
  - [ ] each session is graded by an independent reader ([prompt](../../docs/evidence/2026-12-24-eval-noise/reader-prompt.md)) with the case's grader texts, results and cost in `docs/evidence/<date>-eval-vs-sessions/`
  - [ ] the owner has kept or changed the bench per the `Source`'s decision rule
  - [ ] the sessions are archived, and the `test/` branches are listed for the owner to delete
- **Out of scope:** finding the cause of a gap (NormandErwan/Claude `plugin-eval-fidelity-gap`).
