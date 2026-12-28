# try-stronger-judge: Compare a stronger judge with Haiku on the stored verdicts
- **Status:** ready
- **Blocked by:** grade-stored-replies
- **Cost:** medium
- **Gain:** high
- **Context:** on the bench's own evals, an independent reader overturned 13 of the 17 FAILs of the Haiku judge it checked, and 1 of 45 PASSes ([report](../../docs/evidence/2026-12-26-bench-rules-own-evals/README.md)). Six of these FAILs came after clearer grader texts, which had been enough on three `backlog` checks ([report](../../docs/evidence/2026-12-25-reworded-judge-checks/README.md)). `claude plugin eval` takes `--judge-model`. Each wrong FAIL costs a reading by an Opus agent.
- **Purpose:** choose the judge of every later series, since each wrong FAIL costs a reading.
- **Hypothesis:** Sonnet makes fewer errors than Haiku on the same replies. Its price is about 15 times higher (`costs.md` of NormandErwan/claude-traces), so it must save readings.
- **Method:**
  1. Grade all 62 replies again with both judges, not only the disputed ones: those were picked because Haiku failed, which would favour Sonnet.
  2. Take the independent reader's verdicts as the reference. The owner reads a sample of the disagreements, since the reader is also a Claude model.
  3. Compare the errors in pairs with McNemar's exact test, which counts only the replies where one judge alone is right: 6 against 0 gives p = 0.03, 8 against 0 gives 0.008.
  4. Give the result per check too: several verdicts on one check are not independent.
  5. Unclear -> repeat on the 110 verdicts of the [removed-skill report](../../docs/evidence/2026-12-25-weak-skill-detection/README.md).
  6. Cost: $1 to $3, from $0.012 per Sonnet verdict and $0.0008 per Haiku one.
- **Next:** find the 62 replies in NormandErwan/claude-traces, then show the owner the test plan and its price.
- **Done when:**
  - [ ] the wrong FAILs and wrong PASSes of both judges are compared on the same replies, with the cost per verdict
  - [ ] the owner has chosen the judge of the next series
