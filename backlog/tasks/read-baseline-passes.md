# read-baseline-passes: Have Sonnet read every verdict of a deciding check
- **Status:** ready
- **Cost:** low
- **Gain:** high
- **Context:** after a run, `ab-test-instructions.py run` lists the judge's FAILs, and the skill asks to read them (step 5). Nothing asks to read a PASS. In three series, the independent reader overturned six PASSes, all in arms without the skill or without the rule: four in [skill or rule removed, Sonnet](../../docs/evidence/2026-12-25-weak-skill-detection/README.md), on one ambiguous check, one in [rule removed, Opus](../../docs/evidence/2026-12-25-removed-rule-on-opus/README.md), one in [the bench's own evals](../../docs/evidence/2026-12-26-bench-rules-own-evals/README.md) (recounted from their `verdicts.jsonl`, 2026-12-27). Such a PASS makes a useful rule look useless. When the rule matters, that arm has few PASSes to read. In two earlier reports, wrong PASSes also fell on arms with the skill (three), so reading that arm alone does not catch them all.
  Owner, 2026-12-30: Sonnet reads every verdict of a deciding check, in both arms, instead of a listing of the PASSes of one arm. Reading the PASSes of one arm only can only lower its score, so it widens the gap. Price: at most $0.24 per deciding check for 2 x 15 runs, at $0.008 a verdict.
  In the [verdicts of #127](../../docs/evidence/2026-12-30-stronger-judge/verdicts.jsonl), the arms with no skill or no plugin hold 44 PASSes of Haiku, 6 of them wrong. Sonnet corrects 3. The 3 others are on `rubric`, whose text allows both verdicts.
- **Purpose:** stop a wrong PASS from making a useful rule look useless.
- **Hypothesis:** none left to measure: the figures above come from the stored verdicts.
- **Method:**
  1. Name the deciding checks on the command line of `run`, in the form `print-p-value` will reuse in `compare`.
  2. Write the test, then send all their verdicts to the second judge: `read_fails_again` in the script, whose verdicts `count_second_verdicts` puts in `compare`.
- **Next:** write the failing test: a PASS of Haiku on a deciding check is graded again, and a PASS on another check is not.
- **Done when:**
  - [ ] `run` has the second judge read every verdict of the deciding checks, whatever the arm, and `compare` counts its verdicts
  - [ ] the skill says so, says what a deciding check is, and puts the price in the test plan
  - [ ] the rule is in the rule-to-case list of `plugins/ab-test-instructions/SPEC.md`
