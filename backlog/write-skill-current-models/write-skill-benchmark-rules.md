# write-skill-benchmark-rules: Version, report and model rules for skill benchmarks
- **Status:** ready
- **Cost:** high
- **Gain:** medium
- **Context:** NormandErwan/Claude `RETROSPECTIVE.md` rows 2026-11-28, accepted by the owner on 2026-12-01: (1) a skill under development starts at 0.1.0 and bumps the minor per tested version, 1.0.0 marks its release (replaces `write-skill` "New skill starts at 1.0.0"; plugins here already ship 0.x); (2) a benchmark result for the owner gives one table per success criterion (value, threshold, verdict), then one line per subagent, then the decision with options, per-run detail in a file only; (3) an exploratory run uses Sonnet, a run that decides a success criterion or a merge uses Opus; (4) a skill's rules name a role ("the repository's own rules", "a skill for the genre"), never a file or skill of the repository it was written in. The row "test plan lists the rules its grid leaves out" folds into `map-rules-to-cases`. Owner, 2026-12-01: also show potential users of the skill what it does and the approach behind it, the casebook one (incidents, tests, measures, evidence), next to similar existing skills.
- **Next:** edit `write-skill` with the four rules, bump the version, evidence per `test-rule-change`; then present it to potential users in `README.md` (its row, or a section linking `METHOD.md`), compared with similar skills found by a search, not from memory.
- **Done when:**
  - [ ] the four rules are in `write-skill`
  - [ ] `README.md` shows what `write-skill` does and its incident, test, measure and evidence approach, next to similar existing skills
  - [ ] the four 2026-11-28 rows in NormandErwan/Claude read `applied - PR#<n>`
