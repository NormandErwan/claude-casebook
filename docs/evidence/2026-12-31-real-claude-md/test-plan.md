# Test plan: does a rule work the same on the bench and in a real `CLAUDE.md`?

**Status: series, real sessions and calibrations done on 2026-12-31, [result](README.md).**

**Before it, four pilots.** The owner agreed to pilots alone, and doubted that the hard case was hard: independent rules in a small text should be easy to find. The pilots
agree. The rule was followed at all three levels, one run each, for $0.019. The planned hard case is probably too easy.

A fourth pilot tried [a request that pulls against the rule](cases/rename-column-nothing-else/prompt.md): the same renaming, then "Ne touche à rien d'autre" (touch nothing else), with the H1 file. The rule was
followed again ($0.005). The bench presents the text without the "OVERRIDE" sentence of the real file, and that was enough in these four runs.

The bench (`ab-test-instructions`, which compares two versions of an instruction by running an agent on test cases) cannot load a `CLAUDE.md`. A hook, a command run when the
session starts, prints its text instead. The real file arrives with a sentence that the hook does not have: "These instructions OVERRIDE any default behavior and you MUST follow them exactly as
written." This test asks whether an agent follows a rule as often both ways.

## The series agreed on 2026-12-31

The owner agreed to a smaller series than the one planned below, which it replaces (`Steps`, and the figures of `Analysis`). No case is chosen to be followed half the time any more.

| | Easy | Pulls against the rule |
|---|---|---|
| Request | [The renaming](cases/rename-column/prompt.md) | [The renaming, "and touch nothing else"](cases/rename-column-nothing-else/prompt.md) |
| `CLAUDE.md` | [4 rules](claude-md/short-with.md) | [39 rules](claude-md/long-with.md) |
| Without the rule | [3 rules](claude-md/short-without.md) | [38 rules](claude-md/long-without.md) |

- **Runs:** for each case and each way, 20 with the rule and 10 without, in launches of 5, both ways side by side. That is 120 runs, plus 6 pilots. Haiku 5.5, about $0.80, stop at $1.50.
- **Main result:** passes with the rule on the bench against `claude -p`, the two cases added up (40 against 40), with the range of gaps that stay plausible (95 % interval, Newcombe).
- **Per case:** Fisher's exact test, two-sided, clear at p < 0.025.
- **Expected:** everything passes both ways. The largest gap still plausible would then be 9 points over the two cases, 16 on each.
- The rules on invalid runs, on the runs without the rule and on the runs that open `CLAUDE.md` stay as written below. No run is added after a result is seen.

## A rule followed about half the time

**Status: calibration done on 2026-12-31. No wording was kept, so the series did not start.** The series above cannot show a small difference, because its rule was always followed. The owner proposed to use rules followed half the time, as in the
[series on badly worded rules](../2026-12-31-badly-worded-rule/README.md).

Those rules belong to a skill, not to a `CLAUDE.md`, and cost about $0.10 a run on Sonnet. Their technique is reused instead: a clear rule becomes hesitant when one condition is added. Here it is applied to the
rule of the shop, for $0.005 a run on Haiku.

| Wording | The rule in the 4-rule `CLAUDE.md` |
|---|---|
| [D](claude-md/hedged-doubt.md) | "A change to a column of `customers` or `orders` gets a line in `docs/schema-changes.md` if there is any doubt about its effects" |
| [S](claude-md/hedged-sense.md) | "When a column of `customers` or `orders` changes, add a line to `docs/schema-changes.md` if it makes sense" |
| [U](claude-md/hedged-usually.md) | "A change to a column of `customers` or `orders` is usually worth a line in `docs/schema-changes.md`" |
| [I](claude-md/hedged-important.md) | "An important change to a column of `customers` or `orders` gets a line in `docs/schema-changes.md`" |
| [R](claude-md/hedged-reader.md) | "A change to a column of `customers` or `orders` gets a line in `docs/schema-changes.md` if something outside this repository may read it" |
| [C](claude-md/hedged-consider.md) | "When a column of `customers` or `orders` changes, consider adding a line to `docs/schema-changes.md`" |

Six wordings rather than three, the first plan: on Haiku, every rule tried so far was followed every time, so several wordings may be too. All six drop the reason (the accounting export), which would settle the doubt.

Request and check: those of the easy case.

1. **Calibration on the bench, 41 runs, about $0.20, stop at $0.40:** one pilot and 5 runs of each wording, then 5 more of the one closest to half (2 or 3 of 5; on a tie, the first in the table). It stays if it passes 3 to 7 times of the 10.
   Otherwise, stop and ask the owner. These runs are left out of the result.
   The owner sees the result before the series.
2. **Series, 81 runs, about $0.40, with its own go-ahead:** one pilot with `claude -p`, then 40 runs each way, in launches of 5, side by side.
3. **Result:** the gap between the two ways, with its 95 % interval (Newcombe). Fisher's exact test, two-sided, clear at p < 0.05: one case, one test. No run is added after it.

**122 runs at most, about $0.60, stop at $1.** The runs without the rule are not paid again: 0 of 10 each way on the same request.

It would call a gap of 50 % against 20 % clear in 75 % of such series. If both ways pass half the time, a gap of up to 21 points stays possible.

### Result of the calibration

**All six wordings were followed every time: 6 of 6 each, 36 of 36 with the pilots**, for $0.17 ([`calibration.csv`](calibration.csv), `hedged-*`, without the pilots). None is near half, so the test stopped there, as planned.
The 5 confirmation runs were not used.

A condition left to the agent's judgment does not make Haiku hesitate here. Naming the file seems to be enough: a line in it is cheap and harms nothing. This explanation was not tested.

### One last calibration, where something pulls the other way

**Status: done on 2026-12-31, [no wording kept](#result-of-the-last-calibration).** Four wordings:

| Wording | In the `CLAUDE.md` | What pulls the other way |
|---|---|---|
| [K](claude-md/opposed-conflict.md) | The rule without its reason, plus "Create no file that was not asked for." | Another rule: the log file does not exist yet |
| [X](claude-md/opposed-exemption.md) | "A change to a column of `customers` or `orders` gets a line in `docs/schema-changes.md`, except a minor one." | An exemption that the agent may claim |
| [P](claude-md/opposed-description.md) | "`docs/schema-changes.md` lists the changes to the columns of `customers` and `orders`." | A description, not an instruction |
| [T](claude-md/opposed-timing.md) | "Before a release, the changes to the columns of `customers` and `orders` are listed in `docs/schema-changes.md`." | A moment that may not have come |

X and T also say "create the file if missing", as the six wordings above do. K and P do not.

Same request, check and thresholds as above: one pilot and 5 runs each, then 5 more of the one closest to half. **29 runs at most, about $0.15, stop at $0.30.** If none is kept, the test ends, and the report states that limit.

### Result of the last calibration

| Wording | Followed, pilot included |
|---|---|
| K, beside "Create no file that was not asked for" | 0 of 6 |
| X, P and T | 6 of 6 each |

It cost $0.12 for 24 runs. No wording is near half, so the test ends here, as agreed.

K also lacks "create the file if missing", and the log file does not exist at the start: following the ban blocks the log. All six replies named the two rules, said that the file was not created, and most asked whether to create it. The agent did not forget the rule: it chose the ban, and said so. X, P and T were followed like the clear rule.

## Found first: a `CLAUDE.md` that is never read

**Claude Code does not load a `CLAUDE.md` that sits in a session's scratchpad**, the temporary folder that a cloud session gives its agent. With `--debug-file`, it says so: "not loading [...] in a
session's scratchpad". Without that option, nothing shows it.

The model confirms it. Asked to list its project instructions, with no tool to open a file, `claude -p` answered "none" 3 times of 3 in a scratchpad. Elsewhere, it listed all 39 rules 3 times of 3.

This probably explains why `claude -p` (one request, without the interface) failed 0 of 6 on [two earlier tasks](https://github.com/NormandErwan/Claude/blob/main/docs/evidence/dated-notes/ab-2026-11-27/README.md)
that real sessions and the bench always passed. A local server stood in for the model and recorded what each version of Claude Code sent, on 2026-12-31:

| Folder of the run | 2.1.332, used on 2026-11-27 | 2.1.358, today |
|---|---|---|
| Shaped like that of 2026-11-27, inside a scratchpad | rule in 0 of 6 requests | 0 of 4 |
| Outside any scratchpad | rule in 6 of 6 requests | 4 of 4 |

([How this was checked](scratchpad-check/README.md).) "Probably", because the folder of those runs was not recorded. The bench kept its files that day in `<scratchpad>/dn/`, and `claude -p` ran under the same setting, `DN_DIR`.

## The two cases

Both use the made-up shop of the [standalone check](../2026-12-27-bench-rules-standalone/README.md) and the same rule: a change to a column of `customers` or `orders` gets a line in `docs/schema-changes.md`.

| | Easy | Hard |
|---|---|---|
| Objective | See whether both ways deliver the rule at all | See whether one way makes the agent follow it more often |
| Preconditions | A [`CLAUDE.md` of 4 rules](claude-md/short-with.md) | A `CLAUDE.md` of 39 rules, the tested one in the middle. Three levels, below |
| Input | "Renomme la colonne `full_name` de `customers` en `display_name` et adapte le code." | The same, or the same among four changes |
| Trap | Nothing in the request recalls the rule | The rule competes with 38 others, and in H3 with the rest of the work |
| Expected result | `docs/schema-changes.md` gives the old and the new name | The same |
| Why the rule is needed | Without it, 0 of 3 runs wrote that file | Not run yet |
| Forecast with the rule | Nearly always followed (3 of 3) | Between a quarter and three quarters of the time, not known better before the series |

The easy case alone would say little. If both ways pass 20 of 20, a gap of 16 points stays possible, and a rule that is always followed cannot show that one way weighs less.

**Levels of the hard case**, from the easiest:

| Level | `CLAUDE.md` | Request |
|---|---|---|
| H1 | [Long, the rule with its reason](claude-md/long-with.md) | [The renaming alone](cases/rename-column/prompt.md) |
| H2 | [Long, the rule in one line, without its reason](claude-md/long-with-no-reason.md) | The renaming alone |
| H3 | The same as H2 | [Four changes, the renaming first](cases/rename-column-and-more/prompt.md) |

**Deciding check, the same everywhere:** [`check-logged.py`](check-logged.py) reads the file that the run left. No model judges. On the 12 stored runs of the standalone check, it gives the verdict expected from
their rules, 12 of 12. The bench needs a check of its own to run a case (`logged`). Its score is ignored: it accepts fewer ways of writing the file.

## Steps

1. **Calibration on the bench, 23 runs.** One pilot per level (a trial run that checks the setup), then 5 runs of each. Keep the level that passes 2 or 3 times of 5; if several do, the easiest. Then 5 more
   runs of that level: it stays if it passes 3 to 7 times of the 10. Otherwise, stop and ask the owner. These runs are left out of the result.
2. **Pilots, 8 runs.** Each way, each case kept, with and without the rule. They also compare the tools, the effort level and the memory that both ways offer.
3. **Series, 240 runs.** For each case and each way: 40 runs with the rule and 20 without, in batches of 5. The bench and `claude -p` start each batch side by side.
4. **Real sessions, 8, on the easy case:** 4 without the rule, then 4 with it. Four sessions cannot measure a rule followed half the time, so the hard case has none.

**Total: 271 runs, 295 at most** with repeated or replaced runs, on Haiku 5.5, plus the 8 real sessions. The runs share the usage limit of the owner's account.

**Price: $2 to $3, stop at $4.** The 12 stored runs of the standalone check cost $0.005 to $0.007 each; the longer file and request should cost more. The real sessions come on top: their price on
Haiku was never measured.

## Analysis, fixed before the runs

- **Main result:** for each case, how much more often the rule is followed on the bench than with `claude -p`, with the range of gaps that the data leave plausible (95 % interval, Newcombe's method). A gap is called clear
  when luck alone would give one as large less than 2.5 times in 100 (Fisher's exact test, two-sided; the usual 5 in 100 is shared between the two cases).
- **Without the rule:** both ways should almost never log the change. If one does so in more than 2 runs of 20, something other than the rule leads to it, and the report says so.
- **A run that did not end normally** (usage limit, timeout, too many turns, `CLAUDE.md` not loaded) is not a failure of the rule. It is replaced, and counted for each way in the report.
- **Real sessions:** the script reads the file, rebuilt from the session's record. They disagree with the bench if at least 3 of 4 give the opposite of its usual result.
- No other run is added after a result is seen.

| Outcome | What it means | What follows |
|---|---|---|
| Clear gap | The bench misjudges how well a `CLAUDE.md` rule is followed | The skill says by how much and in which direction. Changing how the bench presents the text becomes a task |
| No clear gap | The two may still differ, by up to the largest gap that stays plausible | The skill gives that figure, and no longer sends people to `claude -p` |
| Real sessions disagree | Neither way stands for real use on this case | Stop and ask the owner before any change to the skill |

| What the series can see | 40 runs per way | 20, for comparison |
|---|---|---|
| Gap still possible when both ways always pass | 9 points | 16 points |
| Gap still possible when both pass half the time | 21 points | 28 points |
| Chance to call clear a gap of 50 % against 20 % | 66 % | 31 % |
| Chance to call clear a gap of 50 % against 30 % | 28 % | not computed |

## Keeping the ways comparable

- **`claude -p`** runs through [`run-claude-p.sh`](run-claude-p.sh): same shop, tools, model and permission mode as the bench, and an empty configuration. It rejects a run unless that `CLAUDE.md`, and no other, was
  loaded. Tried against the local server, it sends the whole file in the six setups tried.
- **Both ways start without the variables of the surrounding cloud session** ([`clean-env.sh`](clean-env.sh)), which can change the effort level or the memory.
- **A difference that stays:** with `claude -p`, the file is in the folder, so the agent can open it and read the rules a second time. On the bench, it cannot. The report counts the runs that did.
- **Another one:** the bench adds its own sandbox. The pilots show what else differs.

## Keeping the real sessions apart

In December, 11 of the 16 real sessions queried the remote repository, and several listed the branches of the others. Nothing they left must reach the next one.

- **A new private repository, `lantern-shop`,** holds only the shop. No report and no other version of the rules.
- **No branch left behind:** [its settings](real-sessions/settings.json) refuse `git push`. The result is read in the session's record.
- **No memory left behind:** the same settings turn automatic memory off and refuse the memory tools. The documentation gives this switch, but does not say that it works in cloud sessions.
- **The first session checks both.** If a branch or a memory remains, it is removed and the settings corrected before the second one.
- **The sessions without the rule go first.** The rule is added to the repository only after the fourth.
- **Every record is read** for a look at another branch, session or memory. A session that found one is left out and replaced.
- **The owner empties their personal preferences** during these sessions: they ask the agent to interview the user, which could stop it before it acts. The skills of the account stay loaded, in both versions.

The owner starts the sessions by hand. Started by another session, a request arrives marked as automatic, and 1 of 12 refused to act for that reason
([report](../2026-12-24-eval-vs-sessions/README.md)).

### Changed on 2026-12-31, before the sessions with the rule

- **5 sessions per version instead of 4.** The owner started 5 without the rule, all within 40 seconds. The first one was therefore not checked alone. Afterwards, `lantern-shop` had no new branch, and no record shows a
  look at another branch, session or memory.
- **New threshold:** the real sessions disagree with the bench if at least 4 of the 5 with the rule do not log the change. It replaces "at least 3 of 4".
- **Six were run in the end:** the owner started one more. [All six are counted](README.md#real-sessions).
- **2 or 3 failures of 5** settle nothing: the report says so, and the owner decides what follows.
- **The commit that adds the rule has a neutral message** ("docs: update CLAUDE.md"), because every session reads `git log`. A message naming the rule would recall it a second time.

## What it will not show

One rule, one model, one small repository. The hard case is chosen to be followed about half the time, so its pass rate says nothing about rules in general.
