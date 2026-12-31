# compare-real-claude-md: Compare the bench with a real CLAUDE.md
- **Status:** needs owner: start the 5 real sessions with the rule; then go-ahead for a series on a hesitant rule
- **Cost:** high
- **Gain:** medium
- **Context:** `claude plugin eval` never loads a `CLAUDE.md`, so the bench prints it at the start of the session through a hook. Whether the agent follows it as it follows the real file is little known: on Haiku, one version loaded a skill 18 and 19 times of 30 against 20 with `claude -p`, another 17 against 23, unexplained ([calibration](../../docs/evidence/2026-11-16--ab-harness-calibration/README.md)). The bench side had no Bash, the other had some. `claude -p` is not a safe reference by itself: on two cases about a `CLAUDE.md` rule, real sessions passed 8 of 8 and the bench 6 of 6, `claude -p` 0 of 6, for an unknown reason ([NormandErwan/Claude report](https://github.com/NormandErwan/Claude/blob/main/docs/evidence/dated-notes/ab-2026-11-27/README.md)). So compare with real sessions too. `SKILL.md`, "Scripts", still says that testing the framing of a real `CLAUDE.md` needs `claude -p`: correct it with this task's result.
  Found on 2026-12-31, before any paid run: Claude Code does not load a `CLAUDE.md` that sits in a session's scratchpad, which probably explains the 0 of 6 of `claude -p`. The [test plan](../../docs/evidence/2026-12-31-real-claude-md/test-plan.md) gives the evidence, and replaces `Method` and `Next`. The same day, the owner agreed to two cases (one easy, one hard), to a new private repository `lantern-shop` for the real sessions, which they create, and to start these sessions by hand. They can empty their personal preferences during these sessions.
- **Purpose:** know whether a result of the bench on a `CLAUDE.md` rule holds in real use.
- **Hypothesis:** with the rule, the agent passes as often on the bench as in real sessions; without it, it fails on both. `claude -p` may differ, as on the two earlier cases.
- **Method:**
  1. Settle where the shop repository of the standalone check lives, so that real sessions can open it.
  2. One case, one model (Haiku 5.5, half a cent per run in the standalone check), the same tools everywhere, with and without the rule. The main check is a script (is the change logged?), so the choice of the judge does not matter.
  3. Bench and `claude -p`: 20 runs per version each, in 4 batches of 5 (80 runs). Start the two ways side by side; no wait is needed between batches ([report](../../docs/evidence/2026-12-31-runs-launched-together/README.md)).
  4. Real sessions: 4 with the rule and 4 without. That is a coarse check: it sees only a near-total disagreement. A session started by another session carries a mark that can change what it does ([report](../../docs/evidence/2026-12-24-eval-vs-sessions/README.md)): the owner chooses in the test plan between launching them by hand and accepting that limit.
  5. Main result: the gap between ways with the rule, with its confidence interval. A high p-value does not prove that two ways are equal, so the report gives the largest gap still possible.
  6. Cost: $1.50 to $4, a weak estimate, since real sessions were only priced on Sonnet.
- **Next:** the series on a clear rule is done, with no gap seen ([report](../../docs/evidence/2026-12-31-real-claude-md/README.md)). Two steps wait for the owner. On 2026-12-31 they set the order: the real sessions first, then a proposal of hesitant rules to calibrate.
  - The series on a rule followed about half the time, which the owner asked for ([plan](../../docs/evidence/2026-12-31-real-claude-md/test-plan.md#proposed-next-a-rule-followed-about-half-the-time)). Its paid runs are not agreed yet.
  - The real sessions, started by hand, 5 per version. Without the rule: done, 0 of 5 logged the change. `lantern-shop` now holds the rule on `main`. Read the 5 sessions with it: check that each started from that commit, then apply the [threshold](../../docs/evidence/2026-12-31-real-claude-md/test-plan.md#changed-on-2026-12-31-before-the-sessions-with-the-rule).
  - After both: complete the report, then the study, the skill, its changelog and its provenance row.
- **Ruled out:**
  - Making the rule hard to follow with a longer `CLAUDE.md` (39 rules), no reason given, four changes at once, or "touch nothing else" -> followed in all four pilots, and 40 times of 40 for the last one ([test plan](../../docs/evidence/2026-12-31-real-claude-md/test-plan.md)).
- **Done when:**
  - [ ] a report compares the bench and `claude -p` on the same rule, model, tools and number of runs, with real sessions as a coarse check
  - [ ] the study and the skill's "Scripts" section say what was found, the scratchpad included
