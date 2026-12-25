# eval-bench-spec: Write the eval bench's spec and its rule-to-case list
- **Status:** ready
- **Cost:** low
- **Gain:** high
- **Context:** no eval case targets the bench's skill today; only its scripts have tests. `CLAUDE.md` "Layout" gives the `SPEC.md` template, and the skill's own "Rule-to-case list" section says how to tie each rule to a case. Incidents are in `casebook/retrospective.md` and `casebook/provenance.md`. The `SessionStart` line of `bench-rules` moved here from `casebook` with its A/B test waived by the owner (2026-12-25): whether it adds anything to the skill's description was never measured, and `compare-casebook-hook` does not cover it, so the list needs a case or an `uncovered` reason for it. A case cannot launch a paid eval, so cases can check that the agent follows the method, not that the bench measures right: the study carries that second proof.
- **Next:** draft the plugin's `SPEC.md` from the skill, `METHOD.md` "Testing a rule change" and the ledger rows, then list each rule with its case.
- **Done when:**
  - [ ] `SPEC.md` written and reviewed by the owner
  - [ ] each rule of the skill has a planned case or `uncovered: <reason>`, and the owner has approved the list
- **Out of scope:** writing or running the cases (`run-eval-bench-evals`).
