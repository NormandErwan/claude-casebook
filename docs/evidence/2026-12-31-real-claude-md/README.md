# Does a rule work the same on the bench and in a real `CLAUDE.md`?

**Status: the comparison with `claude -p` is done. The 8 real sessions are still to come.**

**Answer so far: yes, on one clear rule.** Haiku 5.5 followed it in 40 runs of 40 on the bench, and in 40 of 40 with the real file. Without the rule, it never did what the rule asks, either way. A gap of up to
9 points between the two ways stays possible.

The bench is `ab-test-instructions`, which compares two versions of an instruction by running an agent on test cases with `claude plugin eval`. That command never loads a `CLAUDE.md`, so the bench
prints its text when the session starts. `claude -p`, which runs one request without the interface, loads the real file. It presents the file with a sentence that the bench does not have: "These instructions
OVERRIDE any default behavior and you MUST follow them exactly as written."

## Result

The rule: a change to a column of `customers` or `orders` gets a line in `docs/schema-changes.md`. A script checks the file, so no model judges.

| Runs that logged the change | Bench | `claude -p` | Gap still plausible |
|---|---|---|---|
| With the rule, "rename the column" (4 rules in the file) | 20 of 20 | 20 of 20 | 16 points |
| With the rule, "rename the column, and touch nothing else" (39 rules) | 20 of 20 | 20 of 20 | 16 points |
| **With the rule, both cases** | **40 of 40** | **40 of 40** | **9 points** |
| Without the rule, both cases | 0 of 20 | 0 of 20 | 16 points |

The last column is the 95 % interval of the gap (Newcombe). All 120 runs ended normally, and none opened `CLAUDE.md` again during its work. Cost: $0.57, and $0.03 for the six pilots (trial runs).

## Found on the way: a `CLAUDE.md` that is never read

Claude Code does not load a `CLAUDE.md` that sits in a session's scratchpad, the temporary folder of a cloud session, and shows no message about it. Asked to list its instructions, `claude -p` answered "none" 3 times of 3
there, and gave all 39 rules 3 times of 3 elsewhere ([how this was checked](scratchpad-check/README.md)).

This probably explains why `claude -p` had failed 0 of 6 on [two earlier tasks](https://github.com/NormandErwan/Claude/blob/main/docs/evidence/dated-notes/ab-2026-11-27/README.md) that the bench and real sessions passed.
The folder of those runs was not recorded, so this is not proven.

## What it means

- **A result of the bench on a clear `CLAUDE.md` rule can be expected to hold with the real file.** The missing "OVERRIDE" sentence made no visible difference, even when the request pulled against the rule.
- **`claude -p` is not unreliable by nature.** Run outside a scratchpad, it agrees with the bench here. When to use which is the task [`choose-runner-by-situation`](../../../backlog/tasks/choose-runner-by-situation.md).

## What it does not prove

- **Weakest point: the rule was always followed.** A rule that the agent often forgets could still be followed more often one way than the other. Four harder cases were tried, one run each, and all passed:
  none was hard enough to show it.
- One rule, one model, one small made-up repository, one hour of one day.
- The 17 and 23 loadings of a skill, of 30, in the [calibration of November](../2026-11-16--ab-harness-calibration/README.md) stay unexplained: this test loads no skill.

## Method

The [test plan](test-plan.md) was committed before the series. Each launch started 5 runs each way, side by side, with the same model, tools and permission mode, on Claude Code 2.1.358. The one difference seen between the
sessions is the number of built-in skills offered: 17 on the bench, 19 with `claude -p`. No run was added or removed.

- [`runs.csv`](runs.csv): one line per run. `python3 analyse.py runs.csv` gives the table.
- [`run-series.sh`](run-series.sh), [`run-claude-p.sh`](run-claude-p.sh), [`clean-env.sh`](clean-env.sh): the launches. [`collect.py`](collect.py) and [`check-logged.py`](check-logged.py): the count.
- Full traces: `short-*`, `long-*` and `claude-p-real-file/` of NormandErwan/claude-traces (private).
