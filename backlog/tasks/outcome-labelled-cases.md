# outcome-labelled-cases: Label rule-change eval cases from later outcomes
- **Status:** ready
- **Cost:** high
- **Gain:** medium
- **Context:** owner ticked it in NormandErwan/Claude#172 (Claude watch, 2026-12-10). [Our PRs doubled every 45 days](https://claude.dev/blog/our-prs-doubled-every-45-days) (claude.dev, 2026-12-08): Anthropic builds its code-review eval from real outcomes (incidents, reverts, fix-forwards, failed canaries) rather than from review comments. Here, cases are written from the rule and graded on the reply alone (`EVALS.md`, `ab-test-instructions`). The repository's outcomes are `casebook/retrospective.md` rows, reverts and follow-up fixes. [exploration of 2026-12-23](../../docs/evidence/2026-12-23-map-rules-to-cases/README.md): of two cases written from the rule, one passed without the plugin and both passed with their rule removed. Hypothesis to check here: cases drawn from real failures are harder to pass without the rule.
- **Next:** list the outcomes recorded since 2026-11-01 (retrospective rows, reverted or fixed-forward commits) and check which existing cases, if any, would have caught each one.
- **Done when:**
  - [ ] `EVALS.md` says how a case is drawn from an outcome (the row or commit it came from, linked in the case)
  - [ ] at least one case derived that way, for an outcome no current case covers
- **Out of scope:** tying cases to rules (`ab-test-instructions`, "Rule-to-case list").
