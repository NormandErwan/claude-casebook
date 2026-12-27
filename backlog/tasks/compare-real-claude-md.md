# compare-real-claude-md: Compare the bench with a real CLAUDE.md
- **Status:** ready
- **Cost:** medium
- **Gain:** medium
- **Context:** `claude plugin eval` never loads a `CLAUDE.md`, so the bench prints it at the start of the session through a hook. Whether the agent follows it as it follows the real file is little known: on Haiku, one version loaded a skill 18 and 19 times of 30 against 20 with `claude -p`, another 17 against 23, unexplained ([calibration](../../docs/evidence/2026-11-16--ab-harness-calibration/README.md)). The bench side had no Bash, the other had some. `claude -p` is not a safe reference by itself: on two cases about a `CLAUDE.md` rule, real sessions passed 8 of 8 and the bench 6 of 6, `claude -p` 0 of 6, for an unknown reason ([NormandErwan/Claude report](https://github.com/NormandErwan/Claude/blob/main/docs/evidence/dated-notes/ab-2026-11-27/README.md)). So compare with real sessions too. `SKILL.md`, "Scripts", still says that testing the framing of a real `CLAUDE.md` needs `claude -p`: correct it with this task's result.
- **Next:** choose one `CLAUDE.md` rule with a known gap, such as those of the [standalone check](../../docs/evidence/2026-12-27-bench-rules-standalone/README.md), and draft the same case for `claude -p` with the real file, with the same tools on both sides. Estimate the cost and ask the owner.
- **Done when:**
  - [ ] a report compares both ways on the same rule, model, tools and number of runs
  - [ ] the study and the skill's "Scripts" section say what was found
