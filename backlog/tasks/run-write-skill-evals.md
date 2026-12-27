# run-write-skill-evals: Run the write-skill evals
- **Status:** ready
- **Blocked by:** list-write-skill-rules
- **Cost:** high
- **Gain:** medium
- **Context:** `plugins/write-skill/evals/` has 3 quality, 3 pressure and 12 trigger cases, never scored (`EVALS.md`). Two retrospective rows of 2026-11-03 plan to re-run `pressure-a1`..`a3` after rewording the skill: this run is their baseline. Launch from a fresh session if over ~100 agent runs. Label each passing case per `ab-test-instructions`, "Rule-to-case list", and check in the pilot that the skill is called.
- **Next:** follow the order of [`EVALS.md`](../../EVALS.md#before-a-scored-run) "Before a scored run": first the `pressure` and `quality` cases without the skill, then a pilot with it. Models and number of runs: `EVALS.md` "Cases".
- **Done when:**
  - [ ] Pilot then full runs of all three suites recorded in a `casebook/provenance.md` row, with cost
  - [ ] `write-skill` listed in `.claude-plugin/marketplace.json` if the evals pass, or the reason it is not in the row
