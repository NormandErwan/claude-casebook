# How often does the bench show a gap between two identical texts?

`bench-rules`, the test bench, runs an agent on a small prepared task (a case) with two versions of a text, several times each, then compares how often each version passes.
Luck alone can make one version pass more often. A **false alarm** is such a gap between two texts that are the same. This report uses calculation and stored runs only. No
new run was made.

**Answer: rarely for a clear gap, often for a small one.** With 5 runs per version, luck puts the new version clearly ahead (at least 4 passes against at most 1) in 3.5 % of
comparisons at worst. It puts it ahead by 2 passes or more in up to 17 %. Counting a gap in either direction doubles these figures: 7 % and 34 %.

Example: a case passes half the time, like a coin that lands on heads. Toss the coin 5 times, then 5 times again. The second five often hold two heads more or two fewer, and nothing about the
coin has changed. Four heads against one is much rarer.

## By calculation

Both versions have the same true rate: the share of runs that would pass if the case ran endlessly. The table gives the chance that the new version comes out ahead by luck. "Worst case" is the
highest chance over all true rates.

| Runs, new and old version | Gap seen | Worst case | True rate 50 % | 70 % | 90 % |
|---|---|---|---|---|---|
| 5 and 5 | 5 of 5 against 0 of 5 | 0.1 % | 0.1 % | under 0.1 % | under 0.1 % |
| 5 and 5 | at least 4 against at most 1 | 3.5 % | 3.5 % | 1.6 % | under 0.1 % |
| 5 and 5 | 3 passes or more | 5.5 % | 5.5 % | 3.9 % | 0.5 % |
| 5 and 5 | 2 passes or more | 17.2 % | 17.2 % | 14.8 % | 5.1 % |
| 3 and 3 | 3 of 3 against 0 of 3 | 1.6 % | 1.6 % | 0.9 % | 0.1 % |
| 2 and 2 | 2 of 2 against 0 of 2 | 6.3 % | 6.3 % | 4.4 % | 0.8 % |
| 5 and 2 | 5 of 5 against 0 of 2 | 1.5 % | 0.8 % | 1.5 % | 0.6 % |
| 5 and 1 | 5 of 5 against 0 of 1 | 6.7 % | 1.6 % | 5.0 % | 5.9 % |

- **Several cases add up.** With six cases that each pass half the time, the new version is ahead by 2 passes or more on at least one of them 68 % of the time, and clearly ahead 19 % of the time.
- **A second series filters most small gaps.** Luck puts the new version ahead by 2 passes or more twice in a row in 3 % of comparisons at worst (17.2 % x 17.2 %).

## In stored runs

- **Sixty runs of one setup, first five against last five.** The setup is the same, so any gap is noise. The judge is the small model (Haiku) that grades each reply. The reader is a stronger model (Opus) that
  graded it again without seeing the judge's verdict. Six cases of the [noise series](../2026-12-24-eval-noise/README.md), passes in each half:

  | Case | Judge | Independent reader |
  |---|---|---|
  | `control-no-backlog` | 5 and 5 | 5 and 5 |
  | `first-use-asks-conventions` | 5 and 4 | 5 and 5 |
  | `next-vs-done-when-conflict` | 4 and 5 | 5 and 5 |
  | `one-task-per-pr-assigned-branch` | 4 and 3 | 5 and 5 |
  | `restate-config` | 5 and 5 | 5 and 4 |
  | `t13-audit-doc` | 1 and 0 | 1 and 0 |

  No gap exceeds one pass. The judge shows one on four cases, and the reader on two.
- **One version of a skill launched twice.** The [calibration](../2026-11-16--ab-harness-calibration/README.md) ran 15 requests, 3 times each on Haiku, to see whether the skill loads when it should. Its report gives both launches as the same
  version; the files do not record it. On 14 requests the count is the same twice, always 0 or 3 of 3. On one it goes from 0 to 1.

## What it means

- **On one or two cases, a clear gap is good evidence. Repeat any other gap of 2 passes or more** before you keep or drop a text because of it. With many cases, also repeat a clear gap that
  appears on only one of them.
- **Luck is a very unlikely explanation for the removed-rule results.** On three cases of the skill `backlog`, removing one rule moved the count [from 5 of 5 to 0 of 5](../2026-12-25-removed-rule-on-opus/README.md). Luck gives this in at most 0.1 % of
  comparisons. That report says 0.8 %, from Fisher's exact test, which counts both directions and does not use a true rate. Both are under 1 %.
- **Two smaller results are weaker.** In the [bench's own evals](../2026-12-26-bench-rules-own-evals/README.md), three requirements stand at 5 of 5 against 0 of 1. If the plugin changed nothing, luck would still give this in up to 6.7 % of
  comparisons, for each. In the two shop examples of the [standalone check](../2026-12-27-bench-rules-standalone/README.md), 2 of 2 against 0 of 2, it is up to 6.3 % per check. These are not the chances that the results are false.
- **Reading the judge's FAILs, for both versions, can remove some false alarms.** On `one-task-per-pr-assigned-branch`, the judge passes 7 runs of 10 and the reader all 10. If the judge's true rate were 70 %, luck would put the new version
  ahead by 2 passes or more in 14.8 % of comparisons. If every run passes, it never does.

## Is a paid series worth it?

**No** (owner, 2026-12-27). It would test what the calculation takes for granted: independent runs and equal setups. It needs a case that passes about half the time, and none of the six above does.
On such a case, counting both directions, about 90 runs ($10) would show three gaps of 2 passes or more on average, and about 430 runs ($47) three clear ones. The price is
$0.11 per run, that of the [removed-rule runs](../2026-12-25-weak-skill-detection/README.md) on Sonnet. A cheaper occasion: launch the same version twice in a series that is planned anyway.

## Limits

- **The calculation assumes independent runs.** Runs of one batch share a moment and a model version, and may vary together. The 60 runs do not test this well. A [later test](../2026-12-31-runs-launched-together/README.md) does.
- **The stored runs can hardly show a false alarm.** Nearly all their cases pass nearly always or nearly never. With equal numbers of runs, luck shows most when a case passes half the time.
- **The 60 runs were made for another purpose.** They were split afterwards into the two batches in which they ran.
- **It covers luck only.** A check that is unclear, or a setup that differs by accident, gives false gaps that no number of runs removes.

[`false-alarms.py`](false-alarms.py) recomputes the figures of the first two sections, except the product of two series.
