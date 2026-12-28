# prefer-script-checks: Prefer a check by script when a file or a branch shows the result
- **Status:** ready
- **Cost:** low
- **Gain:** medium
- **Context:** the judge, a small model, is wrong on some good replies. On the [removed rules on Opus](../../docs/evidence/2026-12-25-removed-rule-on-opus/README.md), the files and git branches alone showed all three gaps. The skill does not say to prefer such a check when writing a case.
- **Purpose:** use the judge only where reading is needed, since a script does not misread.
- **Hypothesis:** some judge checks can be settled by a file or a branch, and a script then agrees with the independent reader at least as often as the judge does.
- **Method:**
  1. List the judge checks of both plugins that a file or a branch could settle.
  2. On stored runs, compare the script's verdict, the judge's and the reader's for two or three of them. No paid run.
  3. Draft the rule from what agrees.
- **Next:** list the judge checks of `plugins/backlog/evals/` and `plugins/ab-test-instructions/evals/` that a file or a branch could settle, with the grader types `claude plugin eval` offers, then draft the rule.
- **Done when:**
  - [ ] the skill says when a script check replaces the judge, and when only the judge can tell
  - [ ] the rule is in the rule-to-case list of `plugins/ab-test-instructions/SPEC.md`
- **Out of scope:** rewriting the existing cases.
