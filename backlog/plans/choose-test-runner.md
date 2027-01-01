# choose-test-runner: Pick the test setup that can show the effect of an instruction
- **Objective:** 4-rule-testing
- **Goal:** someone who tests an instruction (a `CLAUDE.md` rule, a skill, a hook) with `ab-test-instructions` picks, before paying for runs, the setup that can show its effect: `claude plugin eval`, `claude -p` or a real session.
- **Done when:**
  - [ ] the skill `ab-test-instructions` names the setup for each situation, what that setup cannot show, and the evidence or "not tested"
  - [ ] the skill says how to check, before the series, that the tested text reached the agent
- **Tasks:**
  - [ ] choose-runner-by-situation
- **Out of scope:** new paid comparisons of the setups: `compare-skill-real-use` and `compare-vague-rule-claude-md` hold them.
- **Open questions:** does the owner agree to this goal, and to finishing it before `release-sharper-bench`? That release runs its cases on the final text of the skill, which this plan changes.
