# set-evidence-threshold: Choose the p-value threshold and the runs it needs
- **Status:** needs owner: choose the rule among the options of the [report](../../docs/evidence/2026-12-29-evidence-threshold/README.md#the-rule-to-choose)
- **Cost:** low
- **Gain:** high
- **Context:** owner, 2026-12-28: aim at p < 0.05, or even 0.01, and check the law that false positives and false negatives follow. A p-value is the chance of a gap at least this large if both texts were the same. The bench has a table of false alarms ([report](../../docs/evidence/2026-12-27-false-alarms/README.md)), but no threshold, and no figure for the gaps it misses. The count of passes follows a binomial law if runs are independent, not a normal one. The normal law is a poor approximation at 5 runs, and Fisher's exact test does not need it.
- **Purpose:** before any paid run, know which gap a series can show, and how often it would miss it.
- **Hypothesis:** 5 runs per version are enough for a rule removed whole, and too few for a rule followed half the time. First calculation (2026-12-28, Fisher, two-sided), to publish with its script: 5 of 5 against 0 of 5 gives p = 0.008; 5 against 1, or 4 against 0, gives 0.048; 5 against 2 gives 0.17. Chance of detecting a drop from 100 % to 50 %:

  | Runs per version | p < 0.05 | p < 0.01 |
  |---|---|---|
  | 5 | 19 % | 3 % |
  | 10 | 62 % | 17 % |
  | 15 | 94 % | 70 % |
  | 20 | 99 % | 94 % |

  From 90 % to 70 %, 60 runs per version detect the drop 73 % of the time at 0.05.
- **Method:**
  1. Extend `false-alarms.py` with the p-value, the false alarms and the missed gaps, by number of runs and true rates. No paid run.
  2. Add the case of runs that vary together within a batch, and of several cases tested at once (Holm's correction).
  3. Propose the rule to the owner. Starting point: threshold, main check and number of runs fixed before launch; 0.05 to report a gap, 0.01 to remove a rule or change the skill because of it; no run added after seeing the result, unless the plan said so.
  4. Settle what the skill's baseline of one or two runs is for. It shows that a case can fail, but 5 of 5 against 0 of 1 gives p = 0.17, and against 0 of 2, 0.048. Say when a full series of the baseline is needed.
  5. Write the chosen rule in the skill, its passage on the baseline included.
- **Next:** once the owner has chosen, write the rule in the skill, step 4 (baseline) and step 5 (runs), and add it to the rule-to-case list, on the branch `feat/set-evidence-threshold`.
- **Done when:**
  - [x] a report gives, for 5 to 60 runs per version, the false alarms and the missed gaps, with its script
  - [ ] the owner has chosen the threshold and the number of runs
  - [ ] the skill states the rule, and it is in the rule-to-case list of `plugins/ab-test-instructions/SPEC.md`
- **Out of scope:** the rule that accepts a version for release (5 of 5, or 4 of 5 then 4 of 5 more): it judges one version, not a gap.
