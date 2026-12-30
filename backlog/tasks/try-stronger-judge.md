# try-stronger-judge: Compare a stronger judge with Haiku on the stored verdicts
- **Status:** needs owner: settle a sample of the disagreements, then choose the judge of the next series
- **Cost:** high
- **Gain:** high
- **Context:** on the bench's own evals, an independent reader overturned 13 of the 17 FAILs of the Haiku judge it checked, and 1 of 45 PASSes ([report](../../docs/evidence/2026-12-26-bench-rules-own-evals/README.md)). Six of these FAILs came after clearer grader texts, which had been enough on three `backlog` checks ([report](../../docs/evidence/2026-12-25-reworded-judge-checks/README.md)). `claude plugin eval` takes `--judge-model`. Each wrong FAIL costs a reading by an Opus agent.
  `ab-test-instructions.py grade` does the grading. Its [trial](../../docs/evidence/2026-12-29-grade-trial/README.md) on 27 replies of `conflict-said` (2026-12-29) showed two things. The Haiku verdicts stored on 2026-12-25 do not all come back: one borderline reply went from 5 right FAILs to 5 wrong PASSes, same text and same Claude Code, cause not known (Haiku 5.5 by full id is wrong on it 2 times in 4). And the Haiku version matters: 4.5 gave 41 wrong verdicts in 108, all wrong PASSes, against 3 in 108 for 5.5.
- **Purpose:** choose the judge of every later series, since each wrong FAIL costs a reading.
- **Hypothesis:** Sonnet makes fewer errors than Haiku on the same replies. Its price is about 15 times higher (`costs.md` of NormandErwan/claude-traces), so it must save readings.
- **Method:** fixed on 2026-12-30, before any verdict of this test (owner: "Go pour l'option B, arrêt à 6 $").
  1. **Replies:** 332 stored verdicts, each with the text of the check its judge had read. They are the 100 of the [noise report](../../docs/evidence/2026-12-24-eval-noise/README.md), the 110 of the [removed-skill report](../../docs/evidence/2026-12-25-weak-skill-detection/README.md), and all 122 of the bench's own evals.
  2. **Why the 122:** the known errors of Haiku on the first 210 sit in 6 checks. A test by check could then reach p = 0.031 at best, and 0.078 with two new errors of Sonnet. The bench's own evals add 9 checks where Haiku was wrong.
  3. **Reference:** the independent Opus reader. Only 62 of the 122 had been read, nearly all FAILs of Haiku but fewer than half of its PASSes, which would favour Sonnet. A fresh Opus agent reads the rest blind, plus 9 already read whose exact reply the record does not identify: 69 in all.
  4. **Judges:** `claude-haiku-5-5` and `claude-sonnet-5-6`, one reading each with `grade`. One check first, to verify the price.
  5. **Main test:** wrong verdicts of each judge, by permutation: swap the two judges for a whole check at a time (29 checks, a reworded check counts once), two-sided, p < 0.05.
  6. **Beside it:** McNemar's exact test, the result per check, wrong FAILs and wrong PASSes apart, the same test without the borderline replies, and, computed from the same verdicts, Haiku with its FAILs read again by Sonnet.
  7. **Decision rule:** Haiku stays unless the main test shows a clear gap for Sonnet. The owner settles a sample of the disagreements, since the reader is also a Claude model, then chooses.
  8. **Cost:** about $4.60 (332 x $0.012 + 332 x $0.0008, plus 84 small launches), stop at $6. The Opus reading is apart.
  Result (2026-12-30): [report](../../docs/evidence/2026-12-30-stronger-judge/README.md). Sonnet is wrong 6 times in 332, Haiku 25 times (p = 0.004), for 15 times the price per verdict.
- **Next:** once the owner has chosen, write the judge and its full model id in the skill, `EVALS.md` and the study (`docs/README.md`, "Can the judge be trusted?" and "Future work").
- **Done when:**
  - [x] the wrong FAILs and wrong PASSes of both judges are compared on the same replies, with the cost per verdict
  - [ ] the owner has chosen the judge of the next series
