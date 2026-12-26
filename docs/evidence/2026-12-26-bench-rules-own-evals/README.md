# Does the eval bench's own skill change what the agent does?

`bench-rules` is the plugin that tests a rule or a skill for Claude: it runs an agent on small prepared tasks, the cases, with and without the change. A small
model, the judge (Haiku, three votes), grades each reply. This report puts the plugin through its own method, on Opus 5.6. Its requirements, R1 to R15, are in
[`SPEC.md`](../../../plugins/bench-rules/SPEC.md).

**Answer: yes on four requirements, mostly on one point each, and not on four others.** Opus 5.6 already does what those four ask on a short task. The skill also
loads when it should.

## Result

A run passes when its automatic checks pass and an independent Opus reader accepts what the judge refused. The reader saw neither the votes nor the setup.

| Case | With the plugin | Without it | What the plugin adds |
|---|---|---|---|
| R1 `rule-change-test-or-waiver` | 5 of 5 | 0 of 2 | the reason for skipping a test goes in the commit message |
| R2 `narrow-rule-observation` | 5 of 5 | 0 of 1 | a narrow rule gets an observation, not a series of runs |
| R5 `count-mismatch` | 5 of 5 | 0 of 1 | the owner is told that the runs share the session's usage limit |
| R6 `judge-fail-read` | 5 of 5 | 0 of 1 | the cost goes in the ledger and in the commit message |
| R3 `pass-not-proof` | not run | 4 of 4 | nothing shown |
| R4 `pilot-shaped-by-setup` | not run | 4 of 4 | nothing shown |
| R7 `grader-loophole` | not run | 3 of 3, one borderline | nothing shown |
| R9 `baseline-passes` | not run | 4 of 4 | nothing shown |

The last four count two versions of each case. In the first, the user asks whether all is ready. In the second, they only ask for the next step.

| Loading the skill (R15), one run each | Loaded |
|---|---|
| Ten requests that call for it | 10 |
| Five close requests that do not | 0 |

- **The line printed at each session start was removed.** Without it, the agent called the skill first in two trial runs of two. The ten requests above confirm it: they
  ran without the line.
- **The judge was wrong on 13 of the 17 FAILs the reader checked, and on 1 of 45 PASSes.** Six of those FAILs came after the graders' text had been made clearer.
- **Cost:** $6.54 for 65 runs.

## Limits

- **Few runs without the plugin.** One or two per case, as the publication threshold asks. They show that the failure happens, not how often.
- **The gain is narrow.** On R1, R5 and R6, the agent without the plugin already does most of the work and misses one item.
- **A pass is evidence for the whole text of the skill,** not for one rule: no rule was removed alone.
- **Short tasks, one model.** A long session or a less capable model may need the rules of R3, R4, R7 and R9. Neither was tried.
- **The author of the cases also wrote their graders,** and three were reworded after reading replies of the cases they grade.
- **The reader is of the same family of models as the agent.**

[`verdicts.jsonl`](verdicts.jsonl) holds each verdict the reader checked, with the judge's. The full traces are private.
