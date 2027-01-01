# warn-checks-without-verdict: Warn when a check of the judge got no verdict
- **Status:** ready
- **Cost:** low
- **Gain:** medium
- **Context:** when the judge gives no vote ("skipped: cost ceiling", "grader threw: The operation was aborted"), the result file says `passed: false`. `ab-test-instructions.py run` does not list the check among the FAILs of the judge, and `compare` counts it as a failure without a word: one arm can lose passes that nobody judged. Found by the independent review of #129. The private traces hold 49 such checks, all in trials of the judge on stored replies, none in a series. Since `print-p-value`, `compare --deciding` warns of the deciding checks without a verdict (`no_verdict` in `ab_test_instructions/significance.py`). Left: the other checks, `run`, and `regrade`.
- **Next:** write the failing test: a check read by the judge, with no vote, makes `run` and `compare` print a warning that names its case and its arm.
- **Done when:**
  - [ ] `run` and `compare` say how many checks of the judge got no verdict, in which arm
  - [ ] `regrade` reads them, or the warning says what to do instead
