# run-prevent-drift-evals: Run the prevent-drift evals
- **Status:** ready
- **Cost:** medium
- **Gain:** medium
- **Context:** `plugins/prevent-drift/evals/` has 2 cases (`drifted-copies`, `restate-config`), never scored (`EVALS.md`).
- **Next:** pilot one run per arm with `claude plugin eval plugins/prevent-drift --max-cost-usd <cap>`.
- **Done when:**
  - [ ] Pilot then full run recorded in a `casebook/provenance.md` row, with cost
  - [ ] `prevent-drift` listed in `.claude-plugin/marketplace.json` if the evals pass, or the reason it is not in the row
