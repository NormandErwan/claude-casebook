# run-write-hook-evals: Run the write-hook evals
- **Status:** ready
- **Cost:** high
- **Gain:** medium
- **Context:** `plugins/write-hook/evals/` has 5 pressure/control cases and 19 trigger cases, never scored (`EVALS.md`). Trigger cases run with `--ablation none`. Over ~100 agent runs, launch from a fresh session (retrospective row 2026-11-02 on the usage quota). Label each passing case per `ab-test-instructions`, "Rule-to-case list", and check in the pilot that the skill is called.
- **Next:** pilot one run per arm of the `pressure` and `control` tags with the `EVALS.md` command.
- **Done when:**
  - [ ] Pilot then full runs of both suites recorded in a `casebook/provenance.md` row, with cost
  - [ ] `write-hook` listed in `.claude-plugin/marketplace.json` if the evals pass, or the reason it is not in the row
- **Out of scope:** re-checking the harness claim dated 2026-08 (its own retrospective row).
