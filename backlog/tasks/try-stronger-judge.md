# try-stronger-judge: Compare a stronger judge with Haiku on the stored verdicts
- **Status:** ready
- **Cost:** high
- **Gain:** high
- **Context:** on the bench's own evals, an independent reader overturned 13 of the 17 FAILs of the Haiku judge it checked, and 1 of 45 PASSes ([report](../../docs/evidence/2026-12-26-bench-rules-own-evals/README.md)). Six of these FAILs came after clearer grader texts, which had been enough on three `backlog` checks ([report](../../docs/evidence/2026-12-25-reworded-judge-checks/README.md)). `claude plugin eval` takes `--judge-model`. Each wrong FAIL costs a reading by an Opus agent.
  `ab-test-instructions.py grade` does the grading. Its [trial](../../docs/evidence/2026-12-29-grade-trial/README.md) on 27 replies of `conflict-said` (2026-12-29) showed two things. The Haiku verdicts stored on 2026-12-25 do not all come back: one borderline reply went from 5 right FAILs to 5 wrong PASSes, same text and same Claude Code, cause not known (Haiku 5.5 by full id is wrong on it 2 times in 4). And the Haiku version matters: 4.5 gave 41 wrong verdicts in 108, all wrong PASSes, against 3 in 108 for 5.5.
- **Purpose:** choose the judge of every later series, since each wrong FAIL costs a reading.
- **Hypothesis:** Sonnet makes fewer errors than Haiku on the same replies. Its price is about 15 times higher (`costs.md` of NormandErwan/claude-traces), so it must save readings.
- **Method:**
  1. Give both judges by full model id, and grade with Haiku again too: its stored verdicts are not a fair opponent. Grade the 210 verdicts of two series where the reader checked everything: the 100 of the [noise report](../../docs/evidence/2026-12-24-eval-noise/README.md) and the 110 of the [removed-skill report](../../docs/evidence/2026-12-25-weak-skill-detection/README.md). This is the main result.
  2. Take the independent reader's verdicts as the reference. The owner reads a sample of the disagreements, since the reader is also a Claude model.
  3. Compare the errors in pairs with McNemar's exact test, which counts only the replies where one judge alone is right: 6 against 0 gives p = 0.03, 8 against 0 gives 0.008.
  4. Give the result per check too: several verdicts on one check are not independent. Test it again by permutation, swapping the two judges for a whole check at a time. The two tests disagree -> trust the permutation.
  5. Give the 62 verdicts of the bench's own evals apart, as a description only. The reader saw every FAIL of Haiku there and only some of its PASSes, so a test on them would favour Sonnet.
  6. Cost: $2.70 for the 210 verdicts, about $3.50 with the 62, from $0.012 per Sonnet verdict and $0.0008 per Haiku one.
- **Next:** find the replies behind these verdicts in NormandErwan/claude-traces, then show the owner the test plan and its price.
- **Done when:**
  - [ ] the wrong FAILs and wrong PASSes of both judges are compared on the same replies, with the cost per verdict
  - [ ] the owner has chosen the judge of the next series
