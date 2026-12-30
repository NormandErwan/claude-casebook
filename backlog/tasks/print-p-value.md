# print-p-value: Print the p-value of each gap in compare
- **Status:** ready
- **Cost:** low
- **Gain:** medium
- **Context:** `ab-test-instructions.py compare` shows the passes of each arm. The reader must work out alone whether luck explains the gap. It takes one result file per arm: since a series runs in stages (owner, 2026-12-29, [report](../../docs/evidence/2026-12-29-evidence-threshold/README.md#the-rule-to-choose)), it must also add up the files of one arm, one per stage. Today it refuses two files of the same name.
  The owner replaced the procedure of #125 on 2026-12-30: looking after 5, 10 and 15 runs gives luck three chances. Exact false alarms at the worst true rate, then the chance of seeing a drop, computed with the functions of its `threshold.py` (`staged` takes one threshold for all looks, so it must be extended):

  | Procedure | False alarm | Same, correlation 0.1 | 100 % to 50 % | 90 % to 50 % | Runs per version, 100 % to 0 % |
  |---|---|---|---|---|---|
  | 5, 10, 15 at 0.05 (#125) | 4.0 % | 10 % | 94 % | 57 % | 5 |
  | 15 at once, 0.05 | 1.8 % | 4.5 % | 94 % | 54 % | 15 |
  | **5 at 0.01, then 15 in all at 0.05 (chosen)** | 1.8 % | 5.1 % | 94 % | 54 % | 5 |

  The two looks give at most 0.2 % and 1.8 % of false alarms, so 2.0 % together whatever their link. This is the form of the Haybittle-Peto rule of clinical trials, which uses 0.001 at the first look: 0.01 rests on this computation, not on that rule. At 5 runs, only 5 of 5 against 0 of 5 stops. With several deciding checks, both thresholds are divided by their number, so the series always goes to 15.
- **Purpose:** the person who decides sees the strength of the evidence beside the counts.
- **Hypothesis:** none to measure: this is a change of the script, checked by its tests.
- **Method:**
  1. Compute Fisher's exact test in the script, standard library only.
  2. Show it for the deciding checks named on the command line only, with the thresholds divided by their number.
  3. Replace the procedure in the skill (step 5 and its table), `SPEC.md` (R3.9, R3.10), the report and its table on the mistakes of the judge.
  4. Say in the skill that the 10 runs of the second stage go in two launches of 5 per version (proposed to the owner on 2026-12-30, to confirm). The 5.1 % above assumes it: in one launch of 10, false alarms reach 7.9 % at the same correlation (recomputed with `threshold.py`, 2026-12-30).
  5. Say beside the p-value that it covers luck only, not a wrong judge or an unequal setup.
- **Next:** write the failing test: 5 of 5 against 0 of 5 prints 0.008, and 5 of 5 against 2 of 5 prints 0.17.
- **Done when:**
  - [ ] `compare` adds up the files of one arm, and prints the p-value of each deciding check named, never of the others
  - [ ] it refuses arms with different numbers of runs
  - [ ] at 5 and 15 runs per version, it says which look this is and concludes: clear gap, go on to 15, or no gap seen; at any other number, it prints the p-value and says that the procedure gives no conclusion there (`detect-badly-worded-rule` and `compare-real-claude-md` plan 20 runs)
  - [ ] the skill, `SPEC.md` and the report state the new procedure, with the figures above recomputed by a script
  - [ ] below the threshold or not, the output never says that the texts are the same
  - [ ] `scripts/test_cli.py` passes
