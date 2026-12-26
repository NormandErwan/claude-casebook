# try-stronger-judge: Compare a stronger judge with Haiku on the stored verdicts
- **Status:** ready
- **Cost:** medium
- **Gain:** high
- **Context:** on the bench's own evals, an independent reader overturned 13 of the 17 FAILs of the Haiku judge it checked, and 1 of 45 PASSes ([report](../../docs/evidence/2026-12-26-bench-rules-own-evals/README.md)). Six of these FAILs came after clearer grader texts, which had been enough on three `backlog` checks ([report](../../docs/evidence/2026-12-25-reworded-judge-checks/README.md)). `claude plugin eval` takes `--judge-model`. Each wrong FAIL costs a reading by an Opus agent.
- **Next:** estimate the price of grading the 62 stored verdicts again with a Sonnet judge, the way the `judge-check` runs of NormandErwan/claude-traces did, and ask the owner.
- **Done when:**
  - [ ] the wrong FAILs and wrong PASSes of both judges are compared on the same replies, with the cost per verdict
  - [ ] the owner has chosen the judge of the next series
