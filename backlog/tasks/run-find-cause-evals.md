# run-find-cause-evals: Run the find-cause evals
- **Status:** ready
- **Cost:** high
- **Gain:** medium
- **Context:** `plugins/find-cause/evals/` has 2 cases (`recurring-ci-break`, `control-single-bug`), never scored (`EVALS.md`). Over ~100 agent runs, launch from a fresh session: retrospective row 2026-11-02 on the shared usage quota.
- **Next:** pilot one run per arm with `claude plugin eval plugins/find-cause --max-cost-usd <cap>`.
- **Done when:**
  - [ ] Pilot then full run recorded in a `casebook/provenance.md` row, with cost
  - [ ] `find-cause` listed in `.claude-plugin/marketplace.json` if the evals pass, or the reason it is not in the row
