# eval-bench-spec: Write the eval bench's spec and its rule-to-case list
- **Status:** in progress (docs/eval-bench-spec)
- **Cost:** low
- **Gain:** high
- **Context:** no eval case targets the bench's skill today; only its scripts have tests. `CLAUDE.md` "Layout" gives the `SPEC.md` template, and the skill's own "Rule-to-case list" section says how to tie each rule to a case. Incidents are in `casebook/retrospective.md` and `casebook/provenance.md`. The `SessionStart` line of `bench-rules` moved here from `casebook` with its A/B test waived by the owner (2026-12-25): whether it adds anything to the skill's description was never measured, and `compare-casebook-hook` does not cover it, so the list needs a case or an `uncovered` reason for it. A case cannot launch a paid eval, so cases can check that the agent follows the method, not that the bench measures right: the study carries that second proof.
  Decided by the owner, 2026-12-26: the list lives in `SPEC.md`. Of the 39 rules counted then (`SPEC.md` holds the current count), 8 are enforced by the script or the hook (unit tests), 19 get one of nine cases, 12 stay `uncovered` with a reason:
  1. merge of an always-on rule: A/B test, written waiver, wording reviewed before the test
  2. narrow rule: name the effect to observe, judged by reading the reply
  3. pass with the plugin, fail without: rule-to-case list shown, what the pass proves, a rule whose case passes without it stays `uncovered`
  4. contaminated pilot: read the whole reply, spot another rule firing, make the prompt unambiguous
  5. refused run count: announce the count, look for the gap
  6. judge's FAILs: read the trace, read the reply before counting, record measure, result and cost
  7. new grader: try it on a good and a bad reply
  8. `SessionStart` line: with and without it
  9. baseline that passes in the pilot: fix the eval before the full run
  Interview for `SPEC.md`, owner, 2026-12-26: when two qualities conflict, a right conclusion comes first, then cost, then simplicity. The first published version promises Linux only (Claude Code web sessions and WSL included); macOS and Windows are announced as untested.
- **Next:** draft the plugin's `SPEC.md` from the skill, `METHOD.md` "Testing a rule change" and the ledger rows, then list each rule with its case.
- **Done when:**
  - [ ] `SPEC.md` written and reviewed by the owner
  - [ ] each rule of the skill has a planned case or `uncovered: <reason>`, and the owner has approved the list
- **Out of scope:** writing or running the cases (`run-eval-bench-evals`).
