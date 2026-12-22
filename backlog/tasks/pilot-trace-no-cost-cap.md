# pilot-trace-no-cost-cap: Keep the pilot's trace on disk
- **Status:** ready
- **Cost:** low
- **Gain:** medium
- **Context:** NormandErwan/Claude `RETROSPECTIVE.md` row 2026-11-23 (skill-gap), accepted at that ledger's processing on 2026-12-18: `test-rule-change.py preflight` writes the pilot's result JSON in a `TemporaryDirectory` (`check_pilot`), so its reply and trace are gone and the pilot cannot show the setup works (a 26 s pilot at $0.28 could not be read; NormandErwan/Claude task `verify-sources-not-firing`, Ruled out). The cost-cap half of the old task is `hidden-run-time-limit`.
- **Next:** make `preflight` keep the pilot's result JSON at a named path, print that path, the trace path and the reply's last lines.
- **Done when:**
  - [ ] `preflight` leaves the pilot's result JSON and trace on disk and prints their paths and the reply's last lines
  - [ ] `test-rule-change` `SKILL.md` steps 4-5 match the script; `scripts/test_cli.py` passes; plugin version bumped
  - [ ] the 2026-11-23 skill-gap row in NormandErwan/Claude reads `applied - NormandErwan/claude-casebook PR#<n>`
