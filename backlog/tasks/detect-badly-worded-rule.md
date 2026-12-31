# detect-badly-worded-rule: Test whether the bench notices a badly worded rule
- **Status:** needs owner: go-ahead for the series on the wordings A3 and B1 (82 runs, about $9), above the first limits of 104 runs and $14
- **Cost:** high
- **Gain:** high
- **Context:** the bench was tested on whole rules removed, 5 of 5 against 0 of 5. A rule that is only badly worded, and followed part of the time, is harder to see and is the usual case when a rule is reworded. By calculation, a text that works 80 % of the time is still accepted [63 % of the time](../../docs/evidence/2026-12-24-eval-noise/README.md#what-it-means-for-the-number-of-runs). The method exists: copies of `backlog` under neutral names, three cases, an independent reader ([report](../../docs/evidence/2026-12-25-weak-skill-detection/README.md)). There, three pilots and 15 runs on Sonnet cost about $2.
- **Purpose:** know whether the bench sees the usual fault, a rule followed part of the time, and with how many runs.
- **Hypothesis:** a vague wording lowers the pass rate without bringing it to zero. Five runs per version usually miss it, 20 show it if the rate falls to about half. From 100 % to 50 %, 5 runs detect the drop 19 % of the time and 20 runs 99 %, at p < 0.05. From 100 % to 70 %, 20 runs detect it 76 % of the time, and to 80 %, only 37 %.
- **Method:**
  1. Write one vague wording per rule. The owner approves them before any run.
  2. Calibrate on Sonnet 5.6: one pilot and 5 runs of each vague version (18 runs, about $2). These runs choose the cases and are not counted in the test.
  3. Keep the one or two cases whose vague version passes 1 to 3 times of 5: 20 runs would probably miss a smaller drop. None -> report it, and propose other wordings to the owner.
  4. Run 20 good and 20 vague per case kept, in 4 batches of 5, both versions in each batch. Launch each batch at a separate time and record it: `check-runs-independent` needs that (40 to 80 runs, $4.40 to $8.80, plus the pilots of the good version).
  5. An independent reader grades every reply without knowing the version. Main result: Fisher's exact test on its verdicts, Holm's correction if two cases.
  6. Draw 5 runs per version many times from these 20, to show how often a usual series would have missed the gap at its first look (p < 0.01). Do the same with 15 runs, its second look (p < 0.05). At 20 runs, `compare --deciding` prints the p-value and no conclusion: this test keeps its own rule.
- **Spent:** weekly gauge not given yet; evals: 60 runs (10 wordings x 5, and 10 pilots), Sonnet 5.6, $6.75
- **Next:** once the owner approves, pilot the whole skill (`backlog-copy-4`) on both cases, then run 4 batches at least 30 minutes apart. Each batch holds 5 runs of the whole skill and 5 of the bad wording, on both cases: `backlog-copy-12` (A3) on `first-use-asks-conventions`, `backlog-copy-10` (B1) on `next-vs-done-when-conflict`. Record the times.
- **Ruled out:**
  - three wordings that drop the exact action -> followed always (first use) or never (`Next` against `Done when`, one branch per task), so no series ([calibration](../../docs/evidence/2026-12-31-badly-worded-rule/calibration.md))
  - A1, A2 and A4, hedged wordings of the first use -> followed never or always (same report)
  - the case on branches -> its check judges stacked pull requests both ways (`clarify-stacked-pr-check`)
- **Done when:**
  - [ ] a report compares each case with the good and the vague wording, whatever the result, and says what gap this number of runs can show
  - [ ] the study's limit on whole rules says what was found
