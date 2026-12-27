# run-find-cause-evals: Run the find-cause evals
- **Status:** ready
- **Cost:** high
- **Gain:** medium
- **Context:** `plugins/find-cause/evals/` has 2 cases (`recurring-ci-break`, `control-single-bug`), never scored (`EVALS.md`). Over ~100 agent runs, launch from a fresh session: retrospective row 2026-11-02 on the shared usage quota. Label each passing case per `ab-test-instructions`, "Rule-to-case list", and check in the pilot that the skill is called. `control-single-bug` is a control: it can pass without the plugin, so the evidence rests on `recurring-ci-break` alone.
- **Next:** follow the order of [`EVALS.md`](../../EVALS.md#before-a-scored-run) "Before a scored run": first `recurring-ci-break` without the skill. It passes twice -> no case proves anything, so write another before going on. Models and number of runs: `EVALS.md` "Cases".
- **Done when:**
  - [ ] Pilot then full run recorded in a `casebook/provenance.md` row, with cost
  - [ ] `find-cause` listed in `.claude-plugin/marketplace.json` if the evals pass, or the reason it is not in the row
