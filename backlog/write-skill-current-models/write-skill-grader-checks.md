# write-skill-grader-checks: Check each grader by hand before a scored run
- **Status:** ready
- **Cost:** medium
- **Gain:** high
- **Context:** NormandErwan/Claude `RETROSPECTIVE.md` rows 2026-12-09 (skill-gap, `write-documents` evals): a case failed on two rule versions and the agent recalibrated the grader's threshold, which had no recorded basis and contradicted the skill, instead of asking the owner; a new LLM grader went to a paid run unchecked and contradicted another grader of the same case ($0.64). Owner, 2026-12-11: fold into the grader work. NormandErwan/Claude `RETROSPECTIVE.md` row 2026-11-23 (skill-gap): an LLM grader with an escape path ("PASS if it names a new fact") passed 5/5 replies that called a fact from the case's own context new; only the hand read caught it. File graders: PR #31 (closed 2026-12-21, not merged) added `check-file-graders.py`, which is not on `main`; reuse it or say why not. Split from `map-rules-to-cases` (2026-12-21), which keeps the single-rule ablation.
- **Next:** draft the three rules in `write-skill`'s evaluating-skills reference, then test them per `test-rule-change`.
- **Done when:**
  - [ ] `write-skill` (evaluating skills): a new or changed LLM grader is judged by hand on one passing and one failing sample, with its deciding sentence, before any scored run; a case failing on two rule versions has its grader checked (recorded basis, owner's intent) before a third, and a threshold with no recorded basis goes to the owner; a grader's escape path names what does not count (facts already in the case's context); plugin version bumped
  - [ ] the two 2026-12-09 grader rows and the 2026-11-23 escape-path row in NormandErwan/Claude read `applied - NormandErwan/claude-casebook PR#<n>`
