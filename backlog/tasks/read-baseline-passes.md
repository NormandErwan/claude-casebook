# read-baseline-passes: Read the judge's PASSes in the arm without the rule
- **Status:** ready
- **Cost:** low
- **Gain:** high
- **Context:** after a run, `ab-test-instructions.py run` lists the judge's FAILs, and the skill asks to read them (step 5). Nothing asks to read a PASS. In three series, the independent reader overturned six PASSes, all in arms without the skill or without the rule: four in [skill or rule removed, Sonnet](../../docs/evidence/2026-12-25-weak-skill-detection/README.md), on one ambiguous check, one in [rule removed, Opus](../../docs/evidence/2026-12-25-removed-rule-on-opus/README.md), one in [the bench's own evals](../../docs/evidence/2026-12-26-bench-rules-own-evals/README.md) (recounted from their `verdicts.jsonl`, 2026-12-27). Such a PASS makes a useful rule look useless. When the rule matters, that arm has few PASSes to read. In two earlier reports, wrong PASSes also fell on arms with the skill (three), so this reading does not catch them all.
- **Next:** decide how `run` knows which arm lacks the rule (a flag, or `compare`, which sees both arms), then write the failing test.
- **Done when:**
  - [ ] the script lists the judge's PASSes of the arm without the rule, with their traces
  - [ ] the skill asks to read them before saying that a rule changes nothing
  - [ ] the rule is in the rule-to-case list of `plugins/ab-test-instructions/SPEC.md`
