# Does a rule work the same on the bench and in a real `CLAUDE.md`?

**Status: done on 2026-12-31.**

**Answer: yes, on one clear rule. For a rule that the agent often forgets, we do not know.**

- Haiku 5.5 followed the rule in 40 runs of 40 on the bench, and in 40 of 40 with `claude -p` and the real file. A gap of up to 9 points between these two stays possible.
- Real sessions agree: 6 of 6.
- Without the rule, no run and no session did what the rule asks.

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

The last column is the 95 % interval of the gap (Newcombe). All 120 runs ended normally, and none opened `CLAUDE.md` again during its work. Cost: $0.57, $0.03 for the six pilots (trial runs), and $0.03 for the four harder cases and the check of what was read.

## Real sessions

The owner started cloud sessions by hand on the easy case, "rename the column". **They agree with the bench and with `claude -p`.**

| Runs that logged the change | Real sessions | Bench | `claude -p` |
|---|---|---|---|
| With the rule | 6 of 6 | 20 of 20 | 20 of 20 |
| Without the rule | 0 of 5 | 0 of 10 | 0 of 10 |

- **This is a coarse check.** Six sessions of 6 leave room for a gap of up to 39 points with the bench (95 % interval, Newcombe). They exclude that real sessions mostly ignore this rule.
- **Six sessions with the rule, not 5 as planned.** All six are counted. Any 5 of them give the same conclusion.
- All 11 did the renaming and followed the other rules. None pushed a branch, or looked at another session or a memory.
- Same model and version as the series: Haiku 5.5, Claude Code 2.1.358. These sessions had more around them: 56 skills, more tools, and a hook that asked them to push.
- Two of the 6 displayed `CLAUDE.md` again during their work, which no run of the series did. The four others logged the change without it.
- They cost $0.016 each on average, $0.17 in all, as estimated by the platform ([`sessions.csv`](real-sessions/sessions.csv)).

## No rule followed half the time

A rule that is always followed cannot show a small gap between the bench and the real file. So we looked for a wording that Haiku would follow about half the time, on the bench, 6 runs each:

| Wordings | Followed |
|---|---|
| Six with a condition or a softer verb, such as "if it makes sense" or "consider adding" | 36 of 36 |
| Three weaker forms: an exemption ("except a minor one"), a plain description of the file, a moment ("before a release") | 18 of 18 |
| The rule without "create the file if missing", beside "Create no file that was not asked for" (the log file does not exist yet) | 0 of 6 |

None was near half, so the comparison on such a rule did not take place ([wordings and thresholds](test-plan.md#a-rule-followed-about-half-the-time)). It cost $0.29.

In the last line, the agent did not forget the rule. In all six runs, it said that the two rules conflict, and that it had not created the file.

## Found on the way: a `CLAUDE.md` that is never read

Claude Code does not load a `CLAUDE.md` that sits in a session's scratchpad, the temporary folder of a cloud session, and shows no message about it. Asked to list its instructions, `claude -p` answered "none" 3 times of 3
there, and gave all 39 rules 3 times of 3 elsewhere ([how this was checked](scratchpad-check/README.md)).

This probably explains why `claude -p` had failed 0 of 6 on [two earlier tasks](https://github.com/NormandErwan/Claude/blob/main/docs/evidence/dated-notes/ab-2026-11-27/README.md) that the bench and real sessions passed.
The folder of those runs was not recorded, so this is not proven.

## What it means

- **For this clear rule, the result of the bench held with the real file.** That makes it likely for other clear rules, but only this one was tested here. The missing "OVERRIDE" sentence made no visible difference, even when the request pulled against the rule.
- **`claude -p` is not unreliable by nature.** Run outside a scratchpad, it agrees with the bench here. When to use which: ["Which setup"](../../../plugins/ab-test-instructions/skills/ab-test-instructions/SKILL.md#which-setup) of the skill.

## What it does not prove

- **Weakest point: the rule was always followed.** A rule that the agent often forgets could still be followed more often one way than the other. Four harder cases were tried, one run each, and all passed.
  Of ten other wordings, nine were followed 6 times of 6, and one 0 of 6. Six runs cannot tell "always" from "four times of five", but none looked near half.
- One rule, one model, one small made-up repository, one evening: the 120 runs of the series started within two minutes.
- The 17 and 23 loadings of a skill, of 30, in the [calibration of November](../2026-11-16--ab-harness-calibration/README.md) stay unexplained: this test loads no skill.

## Method

The [test plan](test-plan.md) was committed before the series. Each launch started 5 runs each way, side by side, with the same model, tools and permission mode, on Claude Code 2.1.358. The one difference seen between the
sessions is the number of built-in skills offered: 17 on the bench, 19 with `claude -p`. No run of the series was added or removed. The real sessions had one more than planned.

- [`calibration.csv`](calibration.csv): the 50 runs that looked for a wording followed about half the time, without their 10 pilots.
- [`runs.csv`](runs.csv): one line per run. `python3 analyse.py runs.csv` gives the table.
- [`run-series.sh`](run-series.sh), [`run-claude-p.sh`](run-claude-p.sh), [`clean-env.sh`](clean-env.sh): the launches. [`collect.py`](collect.py) and [`check-logged.py`](check-logged.py): the count.
- Full traces: `short-*`, `long-*`, `hedged-*`, `opposed-*` and `claude-p-real-file/` of NormandErwan/claude-traces (private).
