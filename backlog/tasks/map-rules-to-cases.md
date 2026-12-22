# map-rules-to-cases: Tie each eval case to the rule it proves
- **Status:** ready
- **Cost:** medium
- **Gain:** high
- **Context:** `backlog` is out of this task: its rules map to requirements in `plugins/backlog/SPEC.md`, and ablations are out of its budget (owner, 2026-12-19). `casebook/retrospective.md` row 2026-11-26 (skill-gap): the `backlog` 0.3.0 cases came from the design doc's implementation notes, not from the `SKILL.md` rules; 3 of 6 new cases passed without the plugin at pilot; two with-arm fails were grader or fixture faults, found only by reading the runs; `test-rule-change` says "Graders are not checked". The row asks to explore in a separate session before deciding. Also NormandErwan/Claude `RETROSPECTIVE.md` row 2026-11-28 (skill-gap): a benchmark plan left four rules out of its grid and the owner learned it after the run; folded here (owner, 2026-12-01). The `write-skill` grader rules are `write-skill-grader-checks` (split 2026-12-21). Related: NormandErwan/Claude `plugin-eval-fidelity-gap` and `runner-rules-real-sessions` may change the default runner of `test-rule-change`; check their state before editing it.
- **Next:** on a plugin other than `backlog`, list its rules and red flags, then build an arm with one rule alone removed (`test-rule-change.py edit`) and run that rule's case against it.
- **Done when:**
  - [ ] the 2026-11-26 row decided (applied, changed or rejected), with the exploration's result
  - [ ] if applied: `test-rule-change` asks for the rule-to-case list, the single-rule ablation, and a grader check on a known pass and a known fail; plugin version bumped
- **Out of scope:** writing the missing `backlog` cases (`test-backlog-plugin`).
