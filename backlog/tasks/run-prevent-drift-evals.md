# run-prevent-drift-evals: Run the prevent-drift evals
- **Status:** ready
- **Blocked by:** strengthen-prevent-drift-trigger
- **Cost:** medium
- **Gain:** medium
- **Context:** `plugins/prevent-drift/evals/` has 2 cases (`drifted-copies`, `restate-config`), never scored in full (`EVALS.md`). [exploration of 2026-12-23](../../docs/evidence/2026-12-23-map-rules-to-cases/README.md), 3 runs per version: `drifted-copies` passes 3/3 without the plugin, so it is a regression check; `restate-config` is evidence for the skill as a whole (0/3 without, 3/3 with it loaded), not for its rule (3/3 with the rule removed), and the skill's "Good" example is that very case. On Sonnet 5.6, `restate-config` no longer separates clearly without the skill: all 5 replies point to the list, and only the strict reading of `rubric` fails 4 of them, for naming three entries as exceptions; the judge passes all 5 ([report](../../docs/evidence/2026-12-25-weak-skill-detection/README.md)). As they are, the two cases do not support a marketplace decision.
- **Next:** list the skill's rules with their cases (`ab-test-instructions`, "Rule-to-case list"), replace or harden `drifted-copies` until it fails without the plugin, change the situation of `restate-config` and have its `rubric` text say whether naming an exception fails, then follow the order of [`EVALS.md`](../../EVALS.md#before-a-scored-run) "Before a scored run". Models and number of runs: `EVALS.md` "Cases".
- **Done when:**
  - [ ] Pilot then full run recorded in a `casebook/provenance.md` row, with cost
  - [ ] `prevent-drift` listed in `.claude-plugin/marketplace.json` if the evals pass, or the reason it is not in the row
