# list-doubtful-judge-fails: List the judge's FAILs to read after a run
- **Status:** ready
- **Cost:** low
- **Gain:** medium
- **Context:** in the 150 verdicts of the two Sonnet series of 2026-12-24, an independent reader overturned 11 of the judge's 28 FAILs, and 1 of its 122 PASSes. Votes split two to one mark the doubtful FAILs: the reader overturned 6 of 6, against 5 of 22 unanimous ones ([noise](../../docs/evidence/2026-12-24-eval-noise/verdicts.jsonl), [skill alone](../../docs/evidence/2026-12-24-skill-alone-vs-full-setup/verdicts.jsonl)). Three of the six come from two checks reworded since. The publication threshold already asks to read each failed run before counting it, but `test-rule-change.py` only counts the runs that pass each check: it shows neither which run failed nor the votes. A result file holds them, in each grader's `judgeVotes`.
- **Next:** write the failing test: `run` prints each judge FAIL with its case, run, check, votes and trace path, split votes first.
- **Done when:**
  - [ ] `run` prints that list, and says so when there is none
  - [ ] `compare` counts the split votes of each arm
- **Out of scope:** changing a score: the reader decides, not the script.
