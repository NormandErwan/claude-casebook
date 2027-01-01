# Do the bench and a real `CLAUDE.md` agree on a rule followed part of the time?

**Status: series done on 2027-01-01. Its `claude -p` side had a fault of its own, so the gap is not proof of a bias of the bench. The cause is being searched.**

**The fault** (found when the owner asked whether `claude -p` was well isolated): the series gave it `--max-budget-usd 0.03`, and Claude Code then writes in the request "USD budget: $0/$0.03; $0.03 remaining". The bench sends nothing like it. An agent that thinks it has little money left may act less and ask more.
The [comparison on a clear rule](../2026-12-31-real-claude-md/README.md) used the same option on its `claude -p` side.

**Answer: no. On one vague rule of two, the bench gives a very different rate: 48 % against 87 % with `claude -p` and the real file.** On rules that are always or never followed, no gap shows, except a possible one on a clear rule.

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

## What differs between the two

The [first request of each way](compare-requests.py), captured without a model for the case of A2, has the same rules, tools, model settings and instructions. What differs:

| | Bench | `claude -p` |
|---|---|---|
| Git status | before the rules | after the rules, just before the request |
| Title of the rules | `Contents of CLAUDE.md` | `Contents of /full/path/CLAUDE.md` |
| Working folder | temporary, with `claude-eval` in its name | `/root/series-1/claude-p/...` |
| `CLAUDE.md` in the folder | no | yes |

Any of them may be the cause. The comparison of requests of the same day had listed most of them, and could not say whether they mattered.

## What it means

- **A rate measured on the bench is not the rate of real use,** for a rule followed part of the time.
- **Large gaps between no rule and a clear rule still show the same way,** on both rules tested.
- **Comparing two wordings on the bench is at risk** when one is vague: the bench could rank them differently from real use. This was not tested.
- **`claude -p` is the reference here, not the truth.** It loads the real file, but no real session was run.

## What five runs are worth

The 20 launches of 5 runs of A2 on the bench, same text, gave from 0 of 5 to 5 of 5. In the calibration, A2 passed 5 of 5, then 2 of 5.

- **Five runs do not give a rate.** 5 of 5 is compatible with a rule followed 57 % of the time, 0 of 5 with 43 %.
- **Five runs can show that two texts differ,** only when one always passes and the other never does (p = 0.008).
- A3 was run 5 more times for this reason: 0 of 10 in all, so at most 28 %. Against A2 in the same calibration, 7 of 10, the gap is clear (p = 0.003).

## Weakest points

- **The cause is not isolated.**
- One model, one version of Claude Code (2.1.358), three rules, one hour.
- The working folder of `claude -p` holds the words `claude-p` and `series-1`, which no real project has.

## Method

The [test plan](test-plan.md) and the scripts were committed before the series. [`run-series.py`](run-series.py) started 5 runs each way side by side. [`runs.csv`](runs.csv) has one line per run, and `python3 analyse.py compare runs.csv` gives the table. No run was added or removed.
Cost: $2.49 with the 12 pilots. Calibration: 115 runs, $0.48 ([`calibration-in-request.csv`](calibration-in-request.csv)). Traces: NormandErwan/claude-traces (private).
