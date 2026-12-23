# run-write-skill-evals: Run the write-skill evals
- **Status:** ready
- **Blocked by:** compare-eval-real-sessions, list-write-skill-rules
- **Cost:** high
- **Gain:** medium
- **Context:** `plugins/write-skill/evals/` has 3 quality, 3 pressure and 12 trigger cases, never scored (`EVALS.md`). Two retrospective rows of 2026-11-03 plan to re-run `pressure-a1`..`a3` after rewording the skill: this run is their baseline. Launch from a fresh session if over ~100 agent runs. Label each passing case per `test-rule-change`, "Rule-to-case list", and check in the pilot that the skill is called.
- **Next:** pilot one run per arm of the `pressure` and `quality` tags.
- **Done when:**
  - [ ] Pilot then full runs of all three suites recorded in a `casebook/provenance.md` row, with cost
  - [ ] `write-skill` listed in `.claude-plugin/marketplace.json` if the evals pass, or the reason it is not in the row
