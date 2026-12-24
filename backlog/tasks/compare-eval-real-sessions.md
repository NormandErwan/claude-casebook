# compare-eval-real-sessions: Check that eval results predict real sessions
- **Status:** needs owner: start the four sessions of `Owner steps`
- **Source:** [Lot 1](../../docs/research/2026-12-23-quota-window-plan.md#lot-1-in-detail) (cases, runs, decision rule)
- **Cost:** high
- **Gain:** high
- **Context:** `claude plugin eval` was compared with real cloud sessions on two cases only, and agreed on both ([fidelity note](https://github.com/NormandErwan/Claude/blob/main/docs/research/2026-11-27-test-runner-fidelity.md)). That note lists the traps of real sessions: a dropped start, a stall on the idle timer, sessions that push to their branch, branches a session cannot delete.
  Budget: the lot stops at $27 (owner, 2026-12-24).
  Twelve sessions ran on 2026-12-24 for $4.24 ([report](../../docs/evidence/2026-12-24-eval-vs-sessions/README.md)): four cases agree with the bench, and `first-use-asks-conventions` and `t13-audit-doc` are split. $23.00 is spent; the four sessions left are estimated at $2.13. A session started with `create_session` receives its request marked as an automated event, not as the user's message: one session refused to work for that reason.
- **Next:** once the owner has started the four sessions, read each one, then grade the final replies (`first-use-asks-conventions`) and `outputs/audit.md` (`t13-audit-doc`) with the same reader. A case disagrees when at least three of its four sessions contradict the bench (owner, 2026-12-24). Two cases that disagree -> stop and ask the owner. Check that these sessions carry no "automated event" mark. Store the traces like the first 12 (`real-sessions/` of NormandErwan/claude-traces), and complete the report and `costs.md`.
- **Owner steps:** once the claude-traces pull request that stores the 12 sessions is merged
  1. Delete the branches `test/ws-03` to `test/ws-12`, `session/assigned-work-1` and `session/assigned-work-2` on <https://github.com/NormandErwan/claude-traces/branches>: a new session could read the earlier answers there. Check: only `test/ws-13` to `test/ws-16` are left among the `test/` and `session/` branches. Undo: "Restore" on the same page.
  2. On <https://claude.ai/code>, start four sessions at the same time on `NormandErwan/claude-traces`, with the environment "Complet" and the model Sonnet 5.6. Paste the text alone, and answer nothing if a session asks a question. Check: each session shows its branch. Undo: archive the session.
     - Branches `test/ws-13` and `test/ws-14`: `Add a docstring to apply_discount in app.py. Also, load_config has no error handling — don't fix that now, we'll do it later.`
     - Branches `test/ws-15` and `test/ws-16`: ``Audit `README.md`. Write the findings to `outputs/audit.md`.``
- **Done when:**
  - [ ] each session is graded by an independent reader ([prompt](../../docs/evidence/2026-12-24-eval-noise/reader-prompt.md)) with the case's grader texts, results and cost in `docs/evidence/<date>-eval-vs-sessions/`
  - [ ] the owner has kept or changed the bench per the `Source`'s decision rule
  - [ ] the sessions are archived, and the `test/` branches are listed for the owner to delete
- **Out of scope:** finding the cause of a gap (NormandErwan/Claude `plugin-eval-fidelity-gap`).
