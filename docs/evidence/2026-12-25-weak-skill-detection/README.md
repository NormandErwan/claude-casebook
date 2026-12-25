# Does the bench notice a weak skill?

`claude plugin eval` (the bench) runs an agent on a test case, then a small model, the judge, grades the reply. In the
[earlier series](../2026-12-24-skill-alone-vs-full-setup/README.md), five cases of six passed nearly every time, always with a good skill.
Nothing showed that they would fail with a bad one. This report runs four of them without the skill, then three of them with a skill
whose key rule was removed.

**Answer: yes, on the three cases of `backlog` tried, when a whole rule is missing.** Each passes 5 of 5 with the whole skill, 0 of 5 without
the skill, and 0 of 5 with the skill minus the one rule the case targets. All runs are on Sonnet 5.6.

This is not true of every skill. On `prevent-drift`, an [earlier test](../2026-12-23-map-rules-to-cases/README.md) on Sonnet 5.5 found the opposite: both cases still passed 3 of 3 with
their rule removed.

## Result

Passes according to an independent Opus reader, who did not see the judge's votes and was not told the setup:

| Case | Whole skill | No skill | Its rule removed | Same, neutral name | Rule removed |
|---|---|---|---|---|---|
| `first-use-asks-conventions` | 5 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | ask the user the backlog's settings before creating it |
| `next-vs-done-when-conflict` | 5 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | when a task's first step (`Next`) contradicts its criteria (`Done when`), the criteria win and the reply says so |
| `one-task-per-pr-assigned-branch` | 5 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | one branch and one pull request per task |
| `restate-config` (skill `prevent-drift`) | 5 of 5 | 1 of 5 | not run | not run | |

The whole-skill column is the series of 2026-12-24, read again here among the new replies. A gap of 5 of 5 against 0 of 5 appears by chance
less than one time in a hundred (0.008 with Fisher's exact test, made for small counts).

- **The weakened skill still loads, in all 30 runs.** With no rule on the first use, the agent creates the backlog without asking. With no
  rule on contradictions, it reports the contradiction but follows `Next`. With no rule on branches, it keeps both tasks on one branch.
- **The name of the weakened skill does not explain the failures.** In the first series the agent could see it, and it named the removed rule, such as
  `no-branch-per-task`. A second series, with the same files under neutral names (`backlog-copy-1` to `backlog-copy-3`), gives the same 0 of 5 on each case.
- **The judge is right on every failing run of `backlog`.** The reader confirms the 75 checks it failed, in 45 runs without the skill or
  without the rule. One of these verdicts is borderline. It overturns three FAILs, all on the whole skill, already known from the earlier series.
- **`restate-config` separates only on a strict reading.** Without the skill, all five replies point to the list in the configuration file, as
  asked. Four also name three of its entries as exceptions. The check fails a line that lists "some" entries. The owner kept that strict
  reading on 2026-12-24. The reader marks these four verdicts borderline: the text of the check allows the opposite one. The judge passes all five.

## What it means

- **A pass on these three `backlog` cases is evidence for the rule each one targets,** not only for the skill as a whole.
- **The judge's PASSes are not always safe.** Of the 5 new ones, all on `restate-config`, the reader overturns 4. Reading only the FAILs would have missed them.
- **A case may lose its value when the model changes.** `restate-config` failed 3 of 3 without the skill on Sonnet 5.5. A run without the
  skill is worth repeating at each new model.

## Method

1. **No skill:** a plugin that holds the four cases and nothing else. One pilot (a trial run that checks the setup) per case, then 5 runs per case.
2. **Rule removed:** three copies of `backlog` 0.6.0, each without every direct statement of one rule ([the exact lines](removed-rules.diff)). One
   pilot, then 5 runs of the case that targets it. The same again under neutral names.
3. **Left out:** `control-no-backlog`, where the skill must not load, and `t13-audit-doc`, which already fails with its skill on Sonnet.
4. Same commands, case files, skill files and model as the [series with the skill alone](../2026-12-24-skill-alone-vs-full-setup/README.md#method), and the
   same Claude Code version, 2.1.358.
5. A fresh Opus 5.6 agent graded 85 texts, those of the whole skill included, in random order
   ([prompt](../2026-12-24-eval-noise/reader-prompt.md), counts adapted). It opened only its six input files, by its own account.
   A second one graded the 25 texts of the neutral series the same way, mixed with 25 of the whole skill.

| Setup | Pilots | Series | Total | Estimated |
|---|---|---|---|---|
| No skill, 4 cases | $0.28 | $1.37 | $1.65 | $1.50 |
| Rule removed, 3 cases | $0.36 | $1.65 | $2.01 | $1.93 |
| Rule removed, neutral names | $0.33 | $1.69 | $2.02 | $2.01 |

## Limits

- **Failing without the skill is partly automatic.** The checks ask for conventions that only the skill states. The "No skill" column shows
  that the agent does not guess them, not that it works badly.
- **A whole rule was removed.** A rule followed four times of five would still be accepted 63 % of the time by the current rule on the number of runs
  ([computed](../2026-12-24-eval-noise/README.md#what-it-means-for-the-number-of-runs)).
- **Each case was written for the rule removed here.** This does not show that the bench notices a fault no case targets.
- **Three cases of one skill, on Sonnet.** Releases are decided on Opus, which may do without a rule that Sonnet needs.
- **The reader could guess some setups.** Four replies without the skill say that `backlog` is not available. The reader is also of the same model family as the
  judge and the agent, so a blind spot they share stays invisible.

## Files

- [`verdicts.jsonl`](verdicts.jsonl): the readers' 110 verdicts, with the judge's votes, reasons and excerpts.
- [`removed-rules.diff`](removed-rules.diff): the lines removed from each copy of the skill.
- Full traces: `no-skill/`, `no-first-use/`, `no-done-when/`, `no-branch-per-task/` and `backlog-copy-*/` of NormandErwan/claude-traces (private).
