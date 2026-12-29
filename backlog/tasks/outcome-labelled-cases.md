# outcome-labelled-cases: Label rule-change eval cases from later outcomes
- **Status:** ready
- **Blocked by:** try-stronger-judge
- **Cost:** high
- **Gain:** medium
- **Context:** owner ticked it in NormandErwan/Claude#172 (Claude watch, 2026-12-10). [Our PRs doubled every 45 days](https://claude.dev/blog/our-prs-doubled-every-45-days) (claude.dev, 2026-12-08): Anthropic builds its code-review eval from real outcomes (incidents, reverts, fix-forwards, failed canaries) rather than from review comments. Here, cases are written from the rule and graded on the reply alone (`EVALS.md`, `ab-test-instructions`). The repository's outcomes are `casebook/retrospective.md` rows, reverts and follow-up fixes. [exploration of 2026-12-23](../../docs/evidence/2026-12-23-map-rules-to-cases/README.md): of two cases written from the rule, one passed without the plugin and both passed with their rule removed. Hypothesis to check here: cases drawn from real failures are harder to pass without the rule.
- **Purpose:** draw cases from failures that happened, rather than from the rule they are meant to prove.
- **Hypothesis:** a case drawn from a real failure fails more often without the rule than a case written from the rule. One case can illustrate this, not test it.
- **Method:**
  1. List the outcomes, and the case that would have caught each one, if any.
  2. The owner picks one that no case covers.
  3. Write the case, then run it without the rule: it must fail at least once in two runs.
  4. Run the series with and without the rule on Opus 5.6, in the stages of `ab-test-instructions` (step 5: 5 runs per version, up to 15). No clear gap at the end -> report the counts as inconclusive; the case still counts for `Done when`.
  5. Cost: $1 to $4, a weak estimate until the case is written.
- **Next:** list the outcomes recorded since 2026-11-01 (retrospective rows, reverted or fixed-forward commits) and check which existing cases, if any, would have caught each one.
- **Done when:**
  - [ ] `EVALS.md` says how a case is drawn from an outcome (the row or commit it came from, linked in the case)
  - [ ] at least one case derived that way, for an outcome no current case covers
- **Out of scope:** tying cases to rules (`ab-test-instructions`, "Rule-to-case list").
