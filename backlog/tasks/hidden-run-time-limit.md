# hidden-run-time-limit: Bound paid runs by a time limit the agent does not see
- **Status:** ready
- **Cost:** medium
- **Gain:** medium
- **Context:** NormandErwan/Claude `RETROSPECTIVE.md` row 2026-11-23 (new-preference), accepted at that ledger's processing on 2026-12-18: the owner wants no cost cap on paid runs, since a cap the agent can read changed its replies (all 5 runs of the drift probe's T6 cited the budget); bound each run by a time limit the agent does not see instead. Today `test-rule-change.py run` refuses a paid run without `--max-cost-usd`, and `preflight` caps its pilot at $1. Split from `pilot-trace-no-cost-cap` (2026-12-21).
- **Next:** check in `claude plugin eval --help` and its case format whether a per-run time limit exists that the agent does not see.
- **Done when:**
  - [ ] `run` no longer requires `--max-cost-usd`; each run is bounded by a time limit the agent does not see, or the owner's decision if `claude plugin eval` offers none
  - [ ] `test-rule-change` `SKILL.md` steps 4-5 and its table match the script; `scripts/test_cli.py` passes; plugin version bumped
  - [ ] the 2026-11-23 new-preference row in NormandErwan/Claude reads `applied - NormandErwan/claude-casebook PR#<n>`
