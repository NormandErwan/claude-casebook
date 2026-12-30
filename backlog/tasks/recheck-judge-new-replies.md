# recheck-judge-new-replies: Compare Haiku and Sonnet again on new replies
- **Status:** blocked: waits for 20 checks that are not in the first comparison, with their replies in NormandErwan/claude-traces
- **Cost:** medium
- **Gain:** medium
- **Context:** owner, 2026-12-30: the first comparison depends on its cases and may not generalize, so it is to be repeated several times as traces are added. It used 332 replies, but only 29 checks of four skills ([report](../../docs/evidence/2026-12-30-stronger-judge/README.md)). The test swaps whole checks, so new checks count, not more replies of the same ones. Nine checks of 29 showed a difference (ten with the owner's correction), and the test needs at least 6: hence 20 new checks each time. Also repeat it when the model of a judge changes.
- **Next:** count the checks read by the judge in NormandErwan/claude-traces that are not in `verdicts.jsonl` of the first comparison.
- **Done when:**
  - [ ] both judges have graded the new replies, against a reader who does not see their votes, by the method of the first report
  - [ ] the report gives the new replies alone, then all the replies together
  - [ ] the owner has kept or changed the judge, and this task waits for the next 20 checks
