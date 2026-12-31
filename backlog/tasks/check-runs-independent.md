# check-runs-independent: Check whether runs of one batch vary together
- **Status:** needs owner: conclude on the stored runs, or pay for new ones
- **Cost:** medium
- **Gain:** high
- **Context:** every p-value of the bench assumes independent runs. If runs launched together pass or fail together, false alarms rise. Simulation of 2026-12-28, 20 runs per version, true rate 50 %, Fisher at 0.05, correlation of 0.1 within a batch: false alarms in 20 % of comparisons with one batch per version, in 5 % with four batches of 5. Stored runs give only a hint. Nearly all their cases pass always or never, but two checks of `t13-audit-doc` vary. In the [noise report](../../docs/evidence/2026-12-24-eval-noise/README.md), the reader passes `defect-history` 4 then 3 times of 5, and `defect-two-ideas` 2 then 0 times. These gaps fit luck, but two batches of 5 would show a correlation of 0.3 only 15 % of the time (simulation of 2026-12-28). On 2026-12-27 the owner declined a separate paid series ([report](../../docs/evidence/2026-12-27-false-alarms/README.md#is-a-paid-series-worth-it)) and kept the cheaper occasion: launch one version twice in a series planned anyway. This task builds on such a series and adds 20 paid runs to it (about $2.20), which the owner approves with the test plan. Done on 2026-12-31: that series ([report](../../docs/evidence/2026-12-31-badly-worded-rule/README.md)) has three versions between 6 and 14 passes of 20, by batch of 5: A3 with 11 (4, 2, 2, 3), B1 with 7 (2, 1, 2, 2), B2 with 6 (2, 1, 1, 2). Its four batches started at 13:20, 13:52, 14:17 and 14:19 UTC, so the last two are nearly one moment. The verdicts of each run are in its `verdicts.csv`.
  Found on 2026-12-31, before any paid run: the four vague wordings of that series give 16 stored batches, which see a correlation of 0.3 in 80 % of cases, against 61 % for the 8 batches of `Method`. No excess spread appears (permutation test, p = 0.59 on the reader's verdicts). The versions of a batch started 3 seconds apart. No source supports the 30-minute wait ([research](../../docs/research/2026-12-31-time-effects-on-model-scores.md)): do not impose it again without a reason.
- **Purpose:** know whether the p-values can be believed, which is what matters here, rather than whether the counts follow a normal law.
- **Hypothesis:** the passes per batch vary as a binomial law predicts. Finding no excess does not prove independence: 8 batches of 5 detect a correlation of 0.3 in 62 % of cases, and of 0.1 in 16 %.
- **Method:**
  1. Take the case and the vague wording of that series that pass about half the time (A3 is the closest). None does -> stop and ask the owner: record that independence was not tested, or run 8 batches of `t13-audit-doc` (40 runs, about $11 at $0.27 a run on Sonnet).
  2. Add 4 batches of 5 runs of that same version to its first 4, launched at other times.
  3. Compare the spread of the 8 batches with the binomial law, by permutation.
  4. Compare the first 20 runs with the last 20: same text, so a gap is a false alarm. This is one observation, not a rate.
  5. Do both on the independent reader's verdicts, then on the judge's.
- **Next:** show the owner the test plan: 20 more runs of A3 on `first-use-asks-conventions` (arm `backlog-copy-12`), about $2.10 on Sonnet 5.6 at $0.104 a run. The waits between batches serve this task only: say what they cost.
- **Done when:**
  - [ ] a report gives the spread between batches, what it could not detect, and the gap between the two halves; or, if no version passes 6 to 14 runs of 20, says that independence was not tested, and why
  - [ ] the study says what was found, or that nothing was tested
  - [ ] the skill says how to split a series into batches, if the result or the simulation supports it
