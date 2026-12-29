# print-p-value: Print the p-value of each gap in compare
- **Status:** ready
- **Blocked by:** set-evidence-threshold
- **Cost:** low
- **Gain:** medium
- **Context:** `ab-test-instructions.py compare` shows the passes of each arm. The reader must work out alone whether luck explains the gap. It takes one result file per arm: if the owner chooses a series in stages ([report](../../docs/evidence/2026-12-29-evidence-threshold/README.md#the-rule-to-choose)), it must also add up the files of one arm, one per stage.
- **Purpose:** the person who decides sees the strength of the evidence beside the counts.
- **Hypothesis:** none to measure: this is a change of the script, checked by its tests.
- **Method:**
  1. Compute Fisher's exact test in the script, standard library only.
  2. Show it per case, with the corrected value when several cases are compared.
  3. Say beside it that it covers luck only, not a wrong judge or an unequal setup.
- **Next:** write the failing test: 5 of 5 against 0 of 5 prints 0.008, and 5 of 5 against 2 of 5 prints 0.17.
- **Done when:**
  - [ ] `compare` prints the p-value of each case, and the corrected one for several cases
  - [ ] below the threshold or not, the output never says that the texts are the same
  - [ ] `scripts/test_cli.py` passes
