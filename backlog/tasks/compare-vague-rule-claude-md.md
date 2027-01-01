# compare-vague-rule-claude-md: Compare the bench with a real CLAUDE.md on a vague rule of backlog
- **Status:** needs owner: go-ahead for the calibration (34 runs at most, stop at $2.50)
- **Cost:** high
- **Gain:** medium
- **Context:** owner, 2026-12-31: "On peut essayer d'importer des instructions de backlog dans le claude.md et avec les règles vagues qu'on a mesuré à 50% de réussite". The [comparison on a clear rule](../../docs/evidence/2026-12-31-real-claude-md/README.md) could not show a small gap: ten wordings tried on Haiku were each followed 6 times of 6 or 0 of 6.
  - Known in the skill, on Sonnet 5.6: A3 ("if there is any doubt") is followed 29 times of 50, B1 ("if it makes sense") 17 of 50 ([wordings](../../docs/evidence/2026-12-31-badly-worded-rule/hedged-wordings.diff), [50 runs](../../docs/evidence/2026-12-31-runs-launched-together/README.md)). In a `CLAUDE.md`, the agent has the text from the start and does not open a skill: the rates may differ, so they are measured again.
  - Since #139, the bench puts the `CLAUDE.md` in the request, whole, instead of showing it by a hook ([why](../../docs/evidence/2027-01-01-bench-vs-claude-p-requests/README.md)). Before the series: build the arms again, and check again on a few runs that the rule is followed about half the time, since the calibration used the hook. Run `claude -p` with `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1`, as the bench does, or Claude Code's own instructions differ.
  - A script can decide from the files left: no `BACKLOG.md` created for A3; the README links the note and does not summarize it for B1. On earlier runs, such checks gave the reader's verdict 119 times of 120.
- **Next:** show the owner the test plan, then calibrate on the bench:
  1. `CLAUDE.md` = the body of the skill `backlog` 0.6.0, its `references/` files added at the end, with the wording A3 or B1. The mentions of a skill are removed, in the text and in the `BACKLOG.md` of the B1 case. The same text serves both ways, without Bash.
  2. A3 and B1, on Haiku 5.5 and on Sonnet 5.6: one pilot and 5 runs each (24 runs). Then 5 more of a pair followed 2 or 3 times of 5, kept if it passes 3 to 7 times of the 10. Haiku first, since its series costs less. If its pair is not kept, 5 more of the best Sonnet pair.
  3. Series, with its own go-ahead: 40 runs each way, bench and `claude -p`. A gap of up to 21 points would stay possible if both pass half the time.
- **Done when:**
  - [ ] a report compares the bench and `claude -p` on a `CLAUDE.md` rule followed 3 to 7 times of 10, or says that no such rule was found
  - [ ] the study and the skill's "Scripts" section say what was found
- **Out of scope:** real sessions: a few of them cannot measure a rule followed half the time.
