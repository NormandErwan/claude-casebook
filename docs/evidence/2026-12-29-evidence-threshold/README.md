# How many runs does a comparison need, and when is a gap real?

The test bench runs an agent on a small prepared task (a case) several times with two versions of a text, then compares how often each version passes. This report gives the size
of gap a series can show, and how often it misses one. It is calculation only: no run was made.

**Answer: five runs per version show a rule that changes everything, and miss most smaller effects.** If a rule takes a case from half of the runs passing to all of them, 5 runs per version show it 19 % of the
time, and 15 runs 94 %. Even 15 runs miss most small effects. The 15 runs need not all be paid: a first look at 5 runs is enough for a rule that changes everything.

**Rule chosen by the owner (2026-12-30):** 5 runs per version, and stop only if p < 0.01. Otherwise 10 more, and conclude on the 15 at p < 0.05. It replaces the rule of 2026-12-29: up to 15 runs, with a look every 5, at p < 0.05. See [the options](#the-rule-to-choose).

## Two ways to be wrong

Take two coins, tossed 5 times each.

- **False alarm.** Both coins are fair, and one gives 5 heads while the other gives 0. You conclude that they differ, and they do not.
- **Missed gap.** One coin always lands on heads, the other half the time. The first gives 5 heads, the second 3. You conclude nothing, although they differ.

The **p-value** guards against the first error only. It is the chance of a gap at least this large if the two versions were the same. "p < 0.05" means that luck alone would do this less than one
time in 20. It comes here from Fisher's exact test, which suits small counts. It counts gaps in both directions.

| Passes | p |
|---|---|
| 5 of 5 against 0 of 5 | 0.008 |
| 5 of 5 against 1 of 5 | 0.048 |
| 5 of 5 against 2 of 5 | 0.17 |
| 10 of 10 against 5 of 10 | 0.033 |
| 10 of 10 against 4 of 10 | 0.011 |

At a given threshold, only more runs reduce the second error.

## What a fixed number of runs shows

The first column of figures is the chance of a false alarm, at the worst true rate (the share of runs that would pass if the case ran endlessly). The others give the chance of seeing a real drop between the
two versions. Example: with 10 runs per version, a drop from 100 % to 50 % is seen 62 % of the time, so missed 38 % of the time.

**Threshold p < 0.05**

| Runs per version | False alarm | 100 % to 0 % | 100 % to 20 % | 100 % to 50 % | 90 % to 50 % | 90 % to 70 % |
|---|---|---|---|---|---|---|
| 5 | 2.1 % | 100 % | 74 % | 19 % | 12 % | 2 % |
| 10 | 1.3 % | 100 % | 99 % | 62 % | 30 % | 6 % |
| 15 | 1.8 % | 100 % | over 99 % | 94 % | 54 % | 15 % |
| 20 | 2.5 % | 100 % | over 99 % | 99 % | 74 % | 24 % |
| 30 | 2.7 % | 100 % | 100 % | over 99 % | 91 % | 37 % |
| 40 | 3.3 % | 100 % | 100 % | over 99 % | 98 % | 53 % |
| 60 | 3.5 % | 100 % | 100 % | 100 % | over 99 % | 73 % |

**Threshold p < 0.01**

| Runs per version | False alarm | 100 % to 0 % | 100 % to 20 % | 100 % to 50 % | 90 % to 50 % | 90 % to 70 % |
|---|---|---|---|---|---|---|
| 5 | 0.2 % | 100 % | 33 % | 3 % | 2 % | under 1 % |
| 10 | 0.3 % | 100 % | 88 % | 17 % | 8 % | under 1 % |
| 15 | 0.5 % | 100 % | over 99 % | 70 % | 30 % | 3 % |
| 20 | 0.5 % | 100 % | over 99 % | 94 % | 49 % | 8 % |
| 30 | 0.6 % | 100 % | 100 % | over 99 % | 74 % | 15 % |
| 40 | 0.5 % | 100 % | 100 % | over 99 % | 90 % | 26 % |
| 60 | 0.6 % | 100 % | 100 % | 100 % | 99 % | 50 % |

No affordable series shows a small drop: 90 % to 70 % takes about 70 runs per version to be seen 80 % of the time at 0.05.

## What stages change

A stage is 5 more runs per version. After each one, the p-value is computed on all the runs so far. Under the threshold, the test stops. Otherwise it goes on, up to a maximum fixed before the first run.
Each look gives luck one more chance, which the false alarms below include.

| Threshold | Most stages | False alarm | 100 % to 0 % | 100 % to 50 % | 90 % to 50 % | 100 % to 80 % |
|---|---|---|---|---|---|---|
| 0.05 | 1 | 2.1 % | 100 %, 5 runs | 19 %, 5 runs | 12 %, 5 runs | 1 %, 5 runs |
| 0.05 | 2 | 3.0 % | 100 %, 5 runs | 63 %, 9 runs | 32 %, 9 runs | 3 %, 10 runs |
| 0.05 | 3 | 4.0 % | 100 %, 5 runs | 94 %, 11 runs | 57 %, 13 runs | 16 %, 15 runs |
| 0.05 | 4 | 5.1 % | 100 %, 5 runs | 99 %, 11 runs | 77 %, 15 runs | 37 %, 19 runs |
| 0.01 | 3 | 0.8 % | 100 %, 5 runs | 70 %, 14 runs | 31 %, 15 runs | 2 %, 15 runs |
| 0.01 | 4 | 1.1 % | 100 %, 5 runs | 94 %, 16 runs | 52 %, 18 runs | 9 %, 20 runs |

The runs are the mean number paid per version. At 0.05, three stages is the most that keeps false alarms under 5 %. At 0.01, four stages go slightly over 1 %.

The threshold can also change from one look to the next. A strict first look keeps most of the chances of luck for the last one:

| Up to 15 runs per version | False alarm | 100 % to 0 % | 100 % to 50 % | 90 % to 50 % | 100 % to 80 % |
|---|---|---|---|---|---|
| Looks at 5, 10 and 15 runs, 0.05 each | 4.0 % | 100 %, 5 runs | 94 %, 11 runs | 57 %, 13 runs | 16 %, 15 runs |
| One look at 15 runs, 0.05 | 1.8 % | 100 %, 15 runs | 94 %, 15 runs | 54 %, 15 runs | 16 %, 15 runs |
| **Looks at 5 runs, 0.01, then 15 runs, 0.05** | **1.8 %** | **100 %, 5 runs** | **94 %, 15 runs** | **54 %, 15 runs** | **16 %, 15 runs** |

Taken alone, the two looks of the last line give at most 0.2 % and 1.8 % of false alarms, so 2.0 % together whatever their link. Clinical trials use the same form, the Haybittle-Peto rule, with 0.001 at the first look. The 0.01 used here rests on this calculation, not on that rule.

## The rule to choose

One case, with runs taken as independent, which nobody has measured yet. The last column shows what happens if the runs of one stage tend slightly to pass or fail together
(a correlation of 0.1) on a case that passes half the time.

| Option | False alarm | Sees 100 % to 50 % | Sees 90 % to 50 % | Sees 100 % to 80 % | Price of the case, both versions | False alarm if runs vary together |
|---|---|---|---|---|---|---|
| 5 runs, p < 0.05 | 2.1 % | 19 % | 12 % | 1 % | $1 | 6 % |
| Up to 10 runs, a look every 5, p < 0.05 | 3.0 % | 63 % | 32 % | 3 % | $1 to $2 | 8 % |
| Up to 15 runs, a look every 5, p < 0.05 | 4.0 % | 94 % | 57 % | 16 % | $1 to $3 | 10 % |
| Up to 20 runs, a look every 5, p < 0.01 | 1.1 % | 94 % | 52 % | 9 % | $1 to $4 | 4 % |
| **5, then 15 runs: p < 0.01 at 5, p < 0.05 at 15 (chosen)** | 1.8 % | 94 % | 54 % | 16 % | $1 or $3 | 5 % |
| 20 runs at once, p < 0.05 (for a measure, not proposed as the usual procedure) | 2.5 % | 99 % | 74 % | 37 % | $4 | 5 % |

Prices count $0.08 for a run without the skill and $0.12 with it: a small case on Opus 5.6 ([`EVALS.md`](../../../EVALS.md#what-it-costs)). Longer cases cost more. A series that finds no gap costs the full price.

Series of 5 runs, or of up to 10, miss too much: a rule that raises a case from 50 % without it to 100 % with it goes unseen four times out of five with 5 runs, and more than one time in three with up to 10.
Why "5, then 15 runs" rather than up to 15: the chances of seeing a gap are nearly the same, with half the false alarms. That holds too if the runs of a stage vary together: 5 % instead of 10 %. In return, a strong gap (100 % to 50 %) takes 15 runs per version on average instead of 11, so about a third more. A total gap still takes 5.
Why "5, then 15 runs" rather than up to 20 at p < 0.01: it sees small gaps more often and costs less at most, for a few more false alarms. The stricter series suits a rule whose wrong adoption would be expensive.
20 runs at once is the size of the series on [badly worded rules](../2026-12-31-badly-worded-rule/test-plan.md), added on 2026-12-31 to compare. It sees more than the chosen procedure, but always costs the full 20 runs, even for a total gap that the chosen one shows with 5.

With the chosen procedure, only 5 of 5 against 0 of 5 stops the test at the first look. The 10 runs that follow go in two launches of 5 per version. The 5 % of the last column assumes it: in one launch of 10, it becomes 7.9 %.

In the table, "100 % to 50 %" is a case that always passes with the rule, and half the time without it. The false alarms are the highest over all pass rates. The rates are examples. The curves give the chance for any rate without the rule, at three rates with it. "Up to 15 runs" is left out to keep them readable: it sees gaps about as often as the chosen procedure, with twice the false alarms.

![Chance of concluding that there is a gap for five ways to choose the number of runs. When the rule helps a lot, "up to 20 runs" and "5, then 15 runs" stay close to each other and well above "5 runs" and "up to 10 runs". "20 runs at once" is above them all. False alarms stay under 2 % for "5, then 15 runs" and under 3 % for "20 runs at once", whatever the pass rate.](curves.svg)

- **A false alarm goes in either direction.** The rule seems to help, or seems to harm, equally often. So a useless rule seems to help in 0.9 % of tests at most with "5, then 15 runs", and 0.5 % with "up to 20 runs" at p < 0.01.
- **The size of the gap is not enough.** With the chosen procedure, 40 points are seen 78 % of the time from 100 % to 60 %, and 44 % of the time from 70 % to 30 %. Luck moves the count most near 50 %.

With any option:

- **Before launch, the plan fixes** the main check (the one whose passes are compared), the runs at each look and its threshold. No run is added after seeing the result unless the plan said so.
- **Several cases:** name the one that decides. If any of them may decide, each gives luck one more chance: divide each threshold by the number of cases. The figures
  above are for one case. With the chosen procedure, a drop from 100 % to 50 % is then seen 85 % of the time with 2 cases, and 70 % with 3 or 6. From 2 cases on, no result at 5 runs can stop the test: it always goes to 15.
- **No gap found is not "the texts are the same".** Say what would have been seen: "a drop from 100 % to 50 % would have shown 94 % of the time". This matters most before **removing a rule because it seems
  useless**: a low threshold does not protect that decision, only enough runs do. Go to 15 runs first, and even then a small effect is missed: with the chosen procedure, a rule that prevents one failure in five goes unseen 84 % of the time.

## When the judge makes mistakes

The figures above assume that each PASS and FAIL is right. Many checks are read by a model, the judge, which is sometimes wrong. Its mistakes blur the gap between the two versions, so a real drop is seen less often. With the chosen procedure (5 runs, p < 0.01,
then 15 in all, p < 0.05):

| Judge | 100 % to 50 % | 90 % to 50 % | 90 % to 70 % |
|---|---|---|---|
| Never wrong | 94 % | 54 % | 15 % |
| Haiku alone | 63 % | 34 % | 9 % |
| Haiku, its FAILs read again by Sonnet | 88 % | 48 % | 13 % |
| Sonnet alone | 89 % | 49 % | 13 % |
| Haiku alone, on one unclear check | 19 % | 12 % | 4 % |

The mistakes are those measured on 332 replies ([report](../2026-12-30-stronger-judge/README.md)): Haiku failed 8 % of the good replies and passed 7 % of the bad ones, Sonnet 1 % and 4 %. The unclear check is `explains-the-gap`, where Haiku failed 5 good replies of 11.

- **Reading the FAILs again recovers most of the loss.** The skill already asks for it.
- **One unclear check costs more than an average judge.** Try each check on stored replies before the series.
- **False alarms do not rise if the judge is wrong as often on both versions,** which this table assumes. If one version words its replies in a way the judge misreads, the gap can be false.

## A rule that harms

A rule can also make a case pass less often. The test counts gaps in both directions, so it sees harm as well as help, at the same threshold: when a case passes half the time with the rule and always without it, the harm is seen 94 % of the time with the chosen procedure.
From 100 % without the rule to 70 % with it, the chance is 48 %. The grey areas of the curves show such cases.

**The case must leave room for harm.** The skill keeps only cases that failed at least once in two runs without the rule. A case that always fails without it cannot get worse. To look for harm, take a case that passes without the rule and that the rule might disturb,
and run both versions as many times. The skill calls such a case a regression check, and now asks for it when a change may harm (owner, 2026-12-29).

## What one or two baseline runs are for

The skill asks for one run of each case without the change, and a second if the first passes. That shows that the case can fail. It does not measure a gap:

| Passes | p |
|---|---|
| 5 of 5 against 0 of 1 | 0.17 |
| 5 of 5 against 0 of 2 | 0.048 |
| 10 of 10 against 0 of 1 | 0.09 |

**Chosen (owner, 2026-12-29):** to say that a text changes the pass rate, give the version without it as many runs as the other. Otherwise, say only that the case failed without it. The 0.048 does not count as a proof
either, because the case was kept precisely because it failed those runs.

The bench's own evals stand on one or two runs without the plugin per case ([report](../2026-12-26-bench-rules-own-evals/README.md)). By this rule they show that the cases can fail, not a measured gap.

## Limits

- **Runs are taken as independent.** The last column of the options shows what a slight correlation does. A batch is a group of runs launched together. At p < 0.05, 20 runs per version in one batch would give 20 % of false alarms,
  against 5 % in four batches of 5. A [later test](../2026-12-31-runs-launched-together/README.md) found no such correlation, and excludes only those above about 0.16.
- **The p-value covers luck only.** A check that is wrong or a setup that differs by accident gives false gaps that no number of runs removes.
- **The true rates are examples.** Before a test, nobody knows whether a rule will move a case from 50 % to 100 % or from 70 % to 90 %.

[`threshold.py`](threshold.py) recomputes every figure in about 10 seconds, and [`test_threshold.py`](test_threshold.py) checks it. [`curves.py`](curves.py) draws the curves from it. The chances are exact, not simulated. They complete the report on [false alarms](../2026-12-27-false-alarms/README.md).
