# detect-badly-worded-rule: Test whether the bench notices a badly worded rule
- **Status:** ready
- **Cost:** medium
- **Gain:** high
- **Context:** the bench was tested on whole rules removed, 5 of 5 against 0 of 5. A rule that is only badly worded, and followed part of the time, is harder to see and is the usual case when a rule is reworded. By calculation, a text that works 80 % of the time is still accepted [63 % of the time](../../docs/evidence/2026-12-24-eval-noise/README.md#what-it-means-for-the-number-of-runs). The method exists: copies of `backlog` under neutral names, three cases, an independent reader ([report](../../docs/evidence/2026-12-25-weak-skill-detection/README.md)). There, three pilots and 15 runs on Sonnet cost about $2.
  With 5 runs per version, luck puts one given version ahead by 2 passes or more in up to 17 % of comparisons ([report](../../docs/evidence/2026-12-27-false-alarms/README.md)), so a vague wording may need a second series.
- **Next:** draft a vague wording for each of the three rules, and show them to the owner with the test plan and its estimate.
- **Done when:**
  - [ ] a report compares each case with the good and the vague wording, whatever the result, and says what gap this number of runs can show
  - [ ] the study's limit on whole rules says what was found
