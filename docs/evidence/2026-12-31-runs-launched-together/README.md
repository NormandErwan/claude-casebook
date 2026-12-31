# Do runs launched together pass or fail together?

The bench (`ab-test-instructions`) compares two versions of an instruction by how often an agent follows each on a test case. Its calculation treats every run as a separate draw.
If runs launched together shared their luck, a good or bad moment could pass for a difference between the versions. This report looks for such a link, and for its change with the delay between runs.

**Answer: no link was found.** Over 28 launches of 5 runs, the results vary from one launch to the next about as much as luck alone would make them (p = 0.40).
We saw no sign that runs close in time are more alike than runs up to four hours apart.

- **A strong link is excluded, a weak one is not.** The correlation (0 = no link, 1 = all runs of a launch end alike) is plausible only [up to about 0.16](#how-large-a-link-could-we-have-missed).
- **At 0.16, the usual series would give 8 % of false alarms instead of 2 %,** for a rule followed half the time.
- **This covers one afternoon,** 13:20 to 17:27 UTC on 2026-12-31, and one model, Sonnet 5.6. It says nothing about runs from different days.

## Result

Each number is how many of the 5 runs of a launch followed the rule, according to an independent Opus reader:

| Wording | Earlier series | New launches | Followed in all |
|---|---|---|---|
| A3, ask for the settings "if there is any doubt" | 4, 2, 2, 3 | 5, 2, 1, 4, 2, 4 | 29 of 50 |
| A5, ask "if the defaults may not suit them" | 0, 0, 3, 1 | | 4 of 20 |
| B1, prefer the criteria "if it makes sense" | 2, 1, 2, 2 | 1, 3, 1, 1, 1, 3 | 17 of 50 |
| B2, the criteria "usually" matter more | 2, 1, 1, 2 | | 6 of 20 |

A3 goes from 1 to 5, which looks unsteady. Luck does that: with a rule followed 58 % of the time, launches of 5 commonly give anything from 1 to 5.

| Test | Launches | Spread found | Spread expected from luck | p | Estimated correlation |
|---|---|---|---|---|---|
| **Main test, set before the runs** | **28** | **26.1** | **24.8** | **0.40** | **0.01** |
| Earlier series alone | 16 | 11.3 | 12.7 | 0.59 | -0.05 |
| New launches alone | 12 | 14.8 | 10.4 | 0.17 | 0.11 |

Spread adds up the squared gaps between each launch and the average of its wording, scaled so that luck gives about 1 per launch.
p is the chance of a spread at least this large if launches did not matter. It comes from shuffling the runs of each wording between its launches (a permutation test).

**The same version, twice.** The earlier and the new runs of one wording use the same text, so a gap between them would be a false alarm. There is none: A3 was followed 11 times of 20, then 18 of 30 (p = 0.78); B1 7 of 20, then 10 of 30 (p = 1.00).
These are two observations, not a rate.

## How large a link could we have missed?

If the true correlation were as given, a spread as small as the one found would be this rare:

| True correlation | 0 | 0.05 | 0.10 | 0.16 | 0.20 | 0.30 |
|---|---|---|---|---|---|---|
| Chance of so little spread | 61 % | 34 % | 16 % | 5 % | 2 % | 0.3 % |

We take 0.16 as the highest plausible value: with a stronger link, so small a spread would appear less than 5 % of the time. Its effect on the usual series (5 runs per version, then 10 more unless the gap is clear), for two versions both followed half the time:

| Correlation | False alarms, the 10 more in two launches of 5 | False alarms, in one launch of 10 |
|---|---|---|
| 0 | 2 % | 2 % |
| 0.10 | 5 % | 8 % |
| 0.16 | 8 % | 13 % |

This supposes that each version has its own luck at each launch. A cause that hits a moment hits both versions when they run side by side, and does less harm.

## Does the delay matter?

Likeness of two runs of the same wording: 0 means no more alike than luck. The last column holds 95 % of what luck gives.

| Time between the two starts | Pairs | Likeness | Luck gives |
|---|---|---|---|
| Under 2 minutes | 298 | 0.01 | -0.10 to 0.12 |
| 2 to 5 minutes | 82 | 0.06 | -0.21 to 0.19 |
| 15 to 30 minutes | 450 | -0.05 | -0.09 to 0.08 |
| 30 to 60 minutes | 527 | -0.04 | -0.08 to 0.07 |
| 1 to 2 hours | 523 | 0.02 | -0.08 to 0.05 |
| 2 to 4 hours | 950 | 0.03 | -0.06 to 0.03 |

A shared moment would show as a likeness that is high at the top and falls with time. Nothing falls. Pairs share runs, so they are not as many separate facts as their number suggests.

## What it means

- **We found no reason to correct the p-values of the bench.** Read one close to 0.05 with care: a weak link would make it look stronger than it is.
- **No wait is needed between two launches.** The 30 minutes imposed on the earlier series had no basis.
- **Launches of 5 rather than 10 stay the advice.** They cost the same, and limit the harm of a link that this test could not see.
- **Both versions side by side, or less than an hour apart, stays the rule.** These data do not require it: they show nothing up to four hours. It guards against causes that this test could not meet, such as [daily cycles and incidents](../../research/2026-12-31-time-effects-on-model-scores.md).

## Were the judges right?

On the 60 new replies, the judges of the bench (Haiku, then Sonnet, which reads each verdict again) agree with the reader every time. Haiku alone was wrong five times, each time a PASS given to a B1 reply that should fail.
On all 140 runs, one verdict differs, on an A5 reply already [reported](../2026-12-31-badly-worded-rule/README.md#were-the-judges-right). With the judges' verdicts, the main test gives the same answer (p = 0.54), and so do the others.

## Limits

- **The weakest point: one afternoon.** Runs from other days, or from a night, could differ.
- **The new launches lean slightly the other way** (0.11, p = 0.17). Luck explains it, but they alone would not exclude a real link.
- **Two cases, four vague wordings, one skill, one model.** A3 and B1 were chosen for the new runs because they pass closest to half the time, where a link shows best.
- **The earlier series was already analysed,** without excess, when the new runs were planned. The main test is not a first look at those 80 runs.
- **Launch and moment are not told apart.** Runs of a launch follow each other within about 100 seconds, so both would show in the same way.

## Method

The [test plan](test-plan.md) fixed the analysis before the runs. The 60 new runs were six pairs of launches, 20 minutes apart, A3 and B1 side by side. All loaded the skill, with no error and no refused tool.

The plan did not fix the ranges of delay, nor the 5 % limit behind 0.16.

**One addition to the plan:** the reader, a fresh Opus 5.6 agent, also read the 40 earlier replies of A3 and B1, mixed with the new ones in random order. A reader stricter than the first would otherwise look like an effect of time. It gave the same 40 verdicts as the first one.

[`analyse.py`](analyse.py) computes every figure from [`verdicts.csv`](verdicts.csv), which holds the start and the verdicts of the 140 runs.
The runs cost $6.65, against $6.60 estimated. The reader comes on top, about 98,000 tokens of the session's usage limit. The traces are in `backlog-copy-10` and `backlog-copy-12` of NormandErwan/claude-traces (private).
