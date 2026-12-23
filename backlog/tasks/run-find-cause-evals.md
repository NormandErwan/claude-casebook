# run-find-cause-evals: Run the find-cause evals
- **Status:** ready
- **Blocked by:** compare-eval-real-sessions
- **Cost:** high
- **Gain:** medium
- **Context:** `plugins/find-cause/evals/` has 2 cases (`recurring-ci-break`, `control-single-bug`), never scored (`EVALS.md`). Over ~100 agent runs, launch from a fresh session: retrospective row 2026-11-02 on the shared usage quota. Label each passing case per `test-rule-change`, "Rule-to-case list", and check in the pilot that the skill is called. `control-single-bug` is a control: it can pass without the plugin, so the evidence rests on `recurring-ci-break` alone.
- **Next:** pilot one run per arm with `test-rule-change.py preflight`.
- **Done when:**
  - [ ] Pilot then full run recorded in a `casebook/provenance.md` row, with cost
  - [ ] `find-cause` listed in `.claude-plugin/marketplace.json` if the evals pass, or the reason it is not in the row
