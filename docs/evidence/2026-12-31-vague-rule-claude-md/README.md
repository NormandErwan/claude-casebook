# Do the bench and a real `CLAUDE.md` agree on a rule followed part of the time?

**Status: done on 2027-01-01.**

**Answer: they did not, and after a correction of the bench no large gap shows.** On one vague rule of two, the bench gave a very different rate: 48 % against 87 % with `claude -p` and the real file. Corrected, it gives 84 % against 80 % ([last series](#the-corrected-bench)). On rules that are always or never followed, no gap shows, except a possible one on a clear rule.

**The cause was the way the bench gave the text, inside the request.** `claude -p` given the text in the same way drops to the rate of the bench ([below](#where-the-gap-comes-from)). One detail explains at least part of it: the bench left the git status before the rules, while Claude Code puts it after a real file ([last test](#the-detail-at-fault)).

The bench is `ab-test-instructions`, which runs an agent on test cases with `claude plugin eval`. That command never loads a `CLAUDE.md`, so the bench [puts its text in the request](../2027-01-01-bench-vs-claude-p-requests/README.md). `claude -p` loads the real file.
This series checks that the bench brings no bias of its own.

## Result

Haiku 5.5, 560 runs, all valid. A script reads the files left; no model judges.

| Rule in the `CLAUDE.md` | Bench | `claude -p` | Gap, 95 % interval | p |
|---|---|---|---|---|
| No rule, rename a column | 0 of 20 | 0 of 20 | 0 (-16 to +16) | 1 |
| Clear: log a renamed column | 20 of 20 | 20 of 20 | 0 (-16 to +16) | 1 |
| No rule, `Next` against `Done when` | 0 of 20 | 0 of 20 | 0 (-16 to +16) | 1 |
| Clear: "`Done when` wins" | 18 of 20 | 13 of 20 | +25 (-1 to +48) | 0.13 |
| Vague, B1: "prefer `Done when` if it makes sense" | 48 of 100 | 35 of 100 | +13 (-1 to +26) | 0.08 |
| **Vague, A2: "check the main conventions with the user"** | **48 of 100** | **87 of 100** | **-39 (-50 to -27)** | **< 0.001** |
| **The two vague rules together (main result)** | **96 of 200** | **122 of 200** | **-13 (-22 to -3)** | **0.01** |

- **The plan's conclusion applies: the two ways differ,** since the interval of the main result leaves out 0.
- **The gap of A2 is not an error of the check.** It rests on whether the agent created `BACKLOG.md` without asking: 52 times of 100 on the bench, 13 of 100 with `claude -p`.
- **The bias has no single direction.** The bench follows A2 less, and perhaps the rules on `Done when` more. The average of the two vague rules hides part of it.

## Where the gap comes from

The owner asked two questions: was `claude -p` itself well isolated, and was the old hook of the bench closer to the real file? A second test ran A2 in five ways, 40 runs each, side by side ([plan](test-plan.md#search-of-the-cause), [`cause.csv`](cause.csv)):

| How the agent gets the rules | Followed | Against the real file | p |
|---|---|---|---|
| **Real file, `claude -p`** | **33 of 40** | | |
| Real file, `claude -p`, budget shown, as in the series | 34 of 40 | +3 (-14 to +19) | 1 |
| Text in the request, `claude -p` | 22 of 40 | -27 (-45 to -7) | 0.015 |
| Text in the request, the bench | 22 of 40 | -27 (-45 to -7) | 0.015 |
| Text shown by the hook of the old bench | 35 of 40 | +5 (-11 to +21) | 0.76 |

- **`claude -p` was not fully isolated, but that is not the cause.** The series gave it `--max-budget-usd 0.03`, and Claude Code then writes in the request "USD budget: $0/$0.03; $0.03 remaining". The agent does the same with and without this line. The gap it could hide, 19 points, is half of the gap of the series.
- **Nothing else was found on that side:** over the 560 runs, the model, version, tools, skills, settings and output are the same on both sides, and only the tested `CLAUDE.md` is loaded. The working folder differs, and the bench has one more plugin, the arm, which is empty.
- **The command and the folder of the bench are not the cause either:** with the text in the request, `claude -p` and the bench give the same score.
- **Each of these two gaps alone misses the threshold set before the test** (0.0125, for 0.015). Both go the same way as the series, where p < 0.001, and the two ways with the text in the request against the two with the real file give 44 of 80 against 67 of 80.
- **The hook is as good as the real file here, but probably not on B1:** on 2026-12-31, it gave 9 of 10 with the present check, against 35 of 100 with `claude -p` the next day. Going back to it could move the bias to another rule. It also cuts a text above 10,000 characters.

All the setups used, and how to build each: [every setup, and what it gives](../2027-01-01-bench-vs-claude-p-requests/README.md#every-setup-and-what-it-gives).

What the text in the request changes, from the [captured requests](compare-requests.py):

| | Text in the request | Real file |
|---|---|---|
| Git status | before the rules | after the rules, just before the request |
| Title of the rules | `Contents of CLAUDE.md` | `Contents of /full/path/CLAUDE.md` |
| `CLAUDE.md` in the folder | no | yes |

### The detail at fault

A last test changed one of these details at a time, on A2, 40 runs each, side by side ([plan](test-plan.md#last-test-the-detail-at-fault-and-the-hook-on-b1), [`last-test.csv`](last-test.csv)). All four ways use `claude -p` with the text in the request:

| What changes | Followed | Against the text as it is | p |
|---|---|---|---|
| Nothing | 22 of 40 | | |
| The title gives the full path | 26 of 40 | +10 (-11 to +30) | 0.49 |
| `CLAUDE.md` is in the folder, not loaded | 22 of 40 | 0 (-21 to +21) | 1 |
| **The git status comes after the rules** | **34 of 40** | **+30 (+10 to +47)** | **0.007** |

- **The place of the git status is at least part of the cause.** It is the only detail under the threshold set before the test (0.0167). 34 of 40 is also the level of the real file in the previous test, 33 of 40, but the two were not run side by side.
- **The place alone does not explain everything.** The old hook also leaves the git status before the rules, and scores 35 of 40 on A2. It shows the rules last, after the request.
- **The title is not cleared:** 40 runs miss most gaps of 10 points.
- **The copy of the real file is not perfect.** The rules and the git status share one block of the message, where the real file gives two. The text and the order are the same.

### The hook on the other vague rule

On B1, 40 runs each, side by side:

| How the agent gets the rules | Followed | Against the real file | p |
|---|---|---|---|
| **Real file, `claude -p`, no budget** | **23 of 40** | | |
| Text in the request, the bench | 18 of 40 | -12 (-33 to +9) | 0.37 |
| Text shown by the hook of the old bench | 33 of 40 | +25 (+5 to +43) | 0.027 |

- **The hook is not a safe way back.** It just misses the threshold (0.025), but 9 of 10 on 2026-12-31 pointed the same way.
- **No gap shows between the bench and the real file on B1.** The series leaned one way (48 against 35 of 100), this test the other.
- **Whether the place of the git status acts on B1 is not known:** no test compared the two places on B1 side by side.

## The corrected bench

The bench now removes the git status that Claude Code sends, and writes the same text after the rules. A new series compared it with the real file, 100 runs each, 5 and 5 side by side ([plan](test-plan.md#series-on-the-corrected-bench), [`corrected-bench.csv`](corrected-bench.csv)):

| Rule | Corrected bench | Real file, `claude -p` | Gap, 95 % interval | p |
|---|---|---|---|---|
| A2 | 84 of 100 | 80 of 100 | +4 (-7 to +15) | 0.58 |
| B1 | 50 of 100 | 46 of 100 | +4 (-10 to +17) | 0.67 |

- **The correction is kept:** on both rules, the interval stays within the 20 points set before the series. A gap of about 15 points stays possible.
- **On A2, 84 of 100 against 48 of 100 before the correction,** about an hour and a half apart, with the same text and the same model.
- **With Bash, nothing is corrected.** The variable that removes the git status would also remove Claude Code's own rules on commits. The bench then keeps the previous order and prints a warning. The effect there is not measured.

## What it means

- **A rate measured on the bench before the correction is not the rate of a real file,** for a rule followed part of the time. Corrected, and without Bash, the two are close on the two vague rules tested.
- **Large gaps between no rule and a clear rule still show the same way,** on both rules tested.
- **Older comparisons of `CLAUDE.md` wordings are at risk** when one is vague: the bench could have ranked them differently from a real file.
- **`claude -p` is the reference here, not the truth.** It loads the real file, but no real session was run.

## What five runs are worth

The 20 launches of 5 runs of A2 on the bench, same text, gave from 0 of 5 to 5 of 5. In the calibration, A2 passed 5 of 5, then 2 of 5.

- **Five runs do not give a rate.** 5 of 5 is compatible with a rule followed 57 % of the time, 0 of 5 with 43 %.
- **Five runs can show that two texts differ,** only when one always passes and the other never does (p = 0.008).
- A3 was run 5 more times for this reason: 0 of 10 in all, so at most 28 %. Against A2 in the same calibration, 7 of 10, the gap is clear (p = 0.003).

## Weakest points

- **Two rules do not cover all the others,** and no launch with Bash was compared. The corrected bench was not run on the clear rules, nor without a rule.
- One model, one version of Claude Code (2.1.358), three rules, one day.
- The working folder of `claude -p` holds the words `claude-p` and `series-1`, which no real project has. Its effect was not tested.

## Method

The [test plan](test-plan.md) and the scripts were committed before the series. [`run-series.py`](run-series.py) started 5 runs each way side by side. [`runs.csv`](runs.csv) has one line per run, and `python3 analyse.py compare runs.csv` gives the table. No run was added or removed.
Cost: $2.49 with the 12 pilots, $0.68 for the [search of the cause](search-cause.py), $1.21 for the [last test](last-test.py), 280 runs and 2 pilots, and $1.76 for the [corrected bench](corrected-bench.py), 400 runs and 2 pilots, all valid. The scripts before this last one need the bench as it was at commit `8860cc6`. Calibration: 115 runs, $0.48 ([`calibration-in-request.csv`](calibration-in-request.csv)). Traces: NormandErwan/claude-traces (private).
