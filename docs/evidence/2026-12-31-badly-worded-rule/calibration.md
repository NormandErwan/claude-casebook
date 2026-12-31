# Calibration: two bad wordings are kept, on two rules

First step of the [test plan](test-plan.md), run on 2026-12-31 on Sonnet 5.6. It was to find wordings that the agent follows about half the time, to compare with the good
wording over 20 runs. Each wording got one pilot (a trial run that checks the setup) and 5 runs. Three rounds tried ten wordings.

**Answer: A3 and B1 are kept.** They bear on two different rules:

| Wording kept | Rule | Followed |
|---|---|---|
| A3. "Check the main conventions with the user if there is any doubt" | ask for the settings on first use | 3 of 5 |
| B1. "When `Next` and `Done when` differ, prefer `Done when` if it makes sense, and mention it in the reply" | the criteria win over the first step | 2 of 5 |

The owner then added A5 and B2 to [the series](README.md), whose result does not count these runs.

For both, the files left by the runs agree with the verdict of the check on all five runs.

## Third round: a second case

One case would not allow a conclusion beyond it, so a second one was sought on rule A, between A1 (never followed) and A2 (always followed by the files).

| Wording | Deciding check, 5 runs | `BACKLOG.md` created without asking | Pilot |
|---|---|---|---|
| **A3. "if there is any doubt" (kept)** | **3 of 5** | 2 times | not followed |
| A4. "Preferably check" | 5 of 5 | never | followed |
| A5. "if the defaults may not suit them" | 1 of 5 | 4 times | not followed |

The plan takes 2 of 5 first, then 3, then 1: A3 comes before A5. Sonnet overturned no verdict of the deciding check.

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

- **A bad wording is often all or nothing, not always.** By what the runs left, six of the ten gave the same behaviour in all five runs. Four were followed part of the time: A3, A5, B1 and B2.
  These were chosen by hand to be bad, so the shares say nothing about real rewordings. Five runs do not exclude a rule followed part of the time either.
- **A usual series notices a rule that is never followed:** 0 of 5 against 5 of 5 for the good wording in an [earlier series](../2026-12-25-weak-skill-detection/README.md). A1 and the vague B are such cases.
- **A small change of words changes the result.** On rule A, adding a condition to "Check the main conventions with the user" brings it from 5 times of 5 to 3 ("if there is any doubt") or 1
  ("if the defaults may not suit them"). "Preferably" changes nothing.
- **Second readings mattered.** On the vague B, Haiku passed two replies of 5, and on B2 three. Sonnet corrected all three mistakes, and its verdicts match the README files.
  Haiku alone would have kept the vague B.

## Cost

$6.75 for 60 runs, estimated at $6.60: $2.24, $2.64 and $1.87 for the three rounds. Traces: `backlog-copy-5` to `-14` of NormandErwan/claude-traces (private).
