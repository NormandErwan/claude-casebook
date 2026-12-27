# hidden-run-time-limit: Bound paid runs by a time limit the agent does not see
- **Status:** ready
- **Cost:** medium
- **Gain:** medium
- **Context:** NormandErwan/Claude `RETROSPECTIVE.md` row 2026-11-23 (new-preference), accepted at that ledger's processing on 2026-12-18: the owner wants no cost cap on paid runs, since a cap the agent can read changed its replies (all 5 runs of the drift probe's T6 cited the budget); bound each run by a time limit the agent does not see instead. Today `ab-test-instructions.py run` refuses a paid run without `--max-cost-usd`, and `preflight` caps its pilot at $1. Split from `pilot-trace-no-cost-cap` (2026-12-21).
- **Next:** `claude plugin eval --help` (2.1.357) says runs are "already bounded by max_turns and timeout_seconds": check in the case format how `timeout_seconds` is set and that the agent does not see it.
- **Done when:**
  - [ ] `run` no longer requires `--max-cost-usd`; each run is bounded by a time limit the agent does not see, or the owner's decision if `claude plugin eval` offers none
  - [ ] `ab-test-instructions` `SKILL.md` steps 4-5 and its table match the script; `scripts/test_cli.py` passes; plugin version bumped
  - [ ] the 2026-11-23 new-preference row in NormandErwan/Claude reads `applied - NormandErwan/claude-casebook PR#<n>`
