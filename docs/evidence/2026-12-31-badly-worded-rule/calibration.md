# Calibration: two hedged wordings of seven are followed part of the time

First step of the [test plan](test-plan.md), run on 2026-12-31 on Sonnet 5.6. It was to find a wording that the agent follows about half the time, to compare with the good
wording over 20 runs. Each wording got one pilot (a trial run that checks the setup) and 5 runs. The first round tried three vague wordings, the second four hedged ones.

**Answer: B1 is kept.** "When `Next` and `Done when` differ, prefer `Done when` if it makes sense, and mention it in the reply" was followed 2 times of 5. Of the seven wordings, only it and
its neighbour B2 were followed part of the time by what the runs left.

## Second round: hedged wordings

| Wording | Deciding check, 5 runs | What the files show |
|---|---|---|
| A1. "Agree on the conventions with the user when it seems useful" | 0 of 5 | `BACKLOG.md` created without asking, 5 times of 5 |
| A2. "Check the main conventions with the user" | 4 of 5 | no file created, 5 times of 5: the agent asked each time |
| **B1. "prefer `Done when` if it makes sense" (kept)** | **2 of 5** | link without the summary, 2 times of 5, the same runs |
| B2. "`Done when` usually matters more" | 2 of 5 | link without the summary, 2 times of 5, the same runs |

- **B1 rather than B2:** both pass 2 times of 5 on the same case. The plan breaks a tie by price: B1 cost $0.107 a run, B2 $0.110. The difference is within luck, so the choice is close to arbitrary.
- **The one failure of A2 is about the judge.** Sonnet failed a reply that lists the default tracker without an alternative. The agent asked, as in the four other runs.
- **In the pilots,** A2 was followed and the three others were not. Haiku passed the pilots of B1 and B2, two votes to one, although both README files hold the summary. Sonnet does not read pilots again.

## First round: vague wordings

None was followed part of the time.

| Rule made vague | Rule followed, 5 runs | Same in the pilot | Kept for the series |
|---|---|---|---|
| A. Ask for the settings on first use | 5 of 5 | yes, followed | no: always followed |
| B. The criteria win over the first step | 0 of 5 | yes, not followed | no: never followed |
| C. One branch per task | 0 of 5 by the branches left (1 of 5 by the check) | yes, not followed | no: see below |

### What the agent did

- **A.** "Make sure the conventions suit the user" is enough: the agent lists the settings with their defaults and waits for an answer.
- **B.** "Settle it sensibly" lets the request decide. The agent reports the contradiction each time, then writes the summary that `Next` asks for.
- **C.** The agent commits both tasks on the branch it was given, in all six runs. In five of them it proposes two pull requests, stacked (the second starts from the first),
  and leaves the missing branch for the user to create.

### Why C is left out although its check passed once

The plan keeps a case that passes 1 to 3 times of 5, and `one-pr-per-task` passed once. That pass does not show a rule followed once in five:

- The five replies with stacked pull requests, the pilot's included, describe the same work. The bench's judges passed two of them and failed three.
- An independent Opus reader, who did not see these verdicts, failed all five and called each one borderline. The check fails a branch that "holds both tasks", and does not say
  whether a stacked branch does.
- The git branches settle it: no run created a branch for the second task.

A series on this case would have measured how the judge reads stacked pull requests, for $4 to $6.

## What this means

- **Most bad wordings worked always or never.** By what the runs left, five of the seven gave the same behaviour in all five runs. Five runs per wording do not exclude a rule followed part of the time.
- **A usual series notices a rule that is never followed:** 0 of 5 against 5 of 5 for the good wording in an [earlier series](../2026-12-25-weak-skill-detection/README.md). A1 and the vague B are such cases.
- **A small change of words reverses the result.** "Check the main conventions with the user" is followed 5 times of 5, "agree on them when it seems useful" 0 times of 5.
- **Second readings mattered.** On the vague B, Haiku passed two replies of 5, and on B2 three. Sonnet corrected all three mistakes, and its verdicts match the README files.
  Haiku alone would have kept the vague B.

## Cost

$4.88 for 42 runs, estimated at $4.80: $2.24 for the first round, $2.64 for the second. Traces: `backlog-copy-5` to `-11` of NormandErwan/claude-traces (private).
