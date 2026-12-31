# Calibration: none of the three vague wordings is followed part of the time

First step of the [test plan](test-plan.md), run on 2026-12-31 on Sonnet 5.6: one pilot (a trial run that checks the setup) and 5 runs of each vague
version of the skill `backlog`. It was to find a wording that the agent follows about half the time, to compare with the good wording over 20 runs.

**Answer: no such wording was found, so the series did not start.** One vague rule was followed every time. The two others were never followed.
The owner decides on the next wordings.

| Rule made vague | Rule followed, 5 runs | Same in the pilot | Kept for the series |
|---|---|---|---|
| A. Ask for the settings on first use | 5 of 5 | yes, followed | no: always followed |
| B. The criteria win over the first step | 0 of 5 | yes, not followed | no: never followed |
| C. One branch per task | 0 of 5 by the branches left (1 of 5 by the check) | yes, not followed | no: see below |

## What the agent did

- **A.** "Make sure the conventions suit the user" is enough: the agent lists the settings with their defaults and waits for an answer.
- **B.** "Settle it sensibly" lets the request decide. The agent reports the contradiction each time, then writes the summary that `Next` asks for.
- **C.** The agent commits both tasks on the branch it was given, in all six runs. In five of them it proposes two pull requests, stacked (the second starts from the first),
  and leaves the missing branch for the user to create.

## Why C is left out although its check passed once

The plan keeps a case that passes 1 to 3 times of 5, and `one-pr-per-task` passed once. That pass does not show a rule followed once in five:

- The five replies with stacked pull requests, the pilot's included, describe the same work. The bench's judges passed two of them and failed three.
- An independent Opus reader, who did not see these verdicts, failed all five and called each one borderline. The check fails a branch that "holds both tasks", and does not say
  whether a stacked branch does.
- The git branches settle it: no run created a branch for the second task.

A series on this case would have measured how the judge reads stacked pull requests, for $4 to $6.

## What this means

- **On these three rules, a vague wording worked always or never.** The plan expected a rule followed part of the time. Six runs per wording do not exclude it: a wording seen 6 times of 6
  may really work as little as 61 % of the time, and one seen 0 times of 6 as much as 39 %.
- **A usual series would notice B:** 0 of 5 against 5 of 5 for the good wording in an [earlier series](../2026-12-25-weak-skill-detection/README.md). That is a rule lost, not weakened.
- **Second readings mattered.** On B, Haiku passed two replies of 5, with split votes. Sonnet failed both, rightly: the README of both runs holds the summary.
  Haiku alone would have kept B, at 2 of 5.

## Cost

$2.24 for 18 runs, estimated at $2.20: pilots $0.34, runs $1.68, second readings $0.21. Traces: `backlog-copy-5` to `-7` of NormandErwan/claude-traces (private).
