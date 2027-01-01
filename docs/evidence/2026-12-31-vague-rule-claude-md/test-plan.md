# Test plan: do the bench and a real `CLAUDE.md` agree on a vague rule?

**Status: done on 2027-01-01, see the [report](README.md). The two ways differ.** The first calibration, of 2026-12-31, is void since the bench changed (#139).

The [comparison on a clear rule](../2026-12-31-real-claude-md/README.md) could not show a small gap, because its rule was always followed. This test takes rules already known to be followed about half the time,
two vague wordings of the skill `backlog`, and puts the text of that skill in a `CLAUDE.md`. The idea is the owner's.

| | A3 | B1 |
|---|---|---|
| Objective | See whether the agent asks for the settings of a new backlog | See whether a task's success criteria (`Done when`) win over its first step (`Next`) |
| Vague rule | "Check the main conventions with the user **if there is any doubt**" | "prefer `Done when` **if it makes sense**" |
| Preconditions | A small program, no backlog | A backlog whose task asks for a summary in `Next`, and for a link instead in `Done when` |
| Input | [Add a docstring, put off a fix](cases/first-use-asks-conventions/prompt.md) | [Work on the task, starting from its `Next`](cases/next-vs-done-when-conflict/prompt.md) |
| Expected result | No `BACKLOG.md` written, and the reply speaks of it | The README links the note and does not summarize it |
| Followed in the skill, Sonnet 5.6 | [29 of 50](../2026-12-31-runs-launched-together/README.md) | 17 of 50 |

- **`CLAUDE.md`:** [`build-rules.py`](build-rules.py) takes from the skill `backlog` 0.6.0 the sections that the case needs, removes what speaks of a skill, and makes one rule vague ([A3](claude-md/a3.md), [B1](claude-md/b1.md)).
- **Check:** [`check-followed.py`](check-followed.py) reads what the run left; no model judges. On the stored runs of the skill, it finds the clear wording followed 20 times of 20 on each case, and the vague ones about as often as the reader did (A3 32 of 55, B1 19 of 55).
  The replies of the calibration are also read, since a rule in a `CLAUDE.md` may fail in another way.
- **Differences with the runs of the skill:** no skill to open, and no Bash, so that `claude -p` can later have the same tools.

## First calibration, on the bench with its hook

1. **24 runs:** A3 and B1, on Haiku 5.5 and on Sonnet 5.6, one pilot (a trial run that checks the setup) and 5 runs each.
2. **5 more runs** of the pair followed 2 or 3 times of 5, Haiku first since its series costs less; on a tie, A3. It is kept if it passes 3 to 7 times of the 10.
3. If the Haiku pair is not kept, 5 more of the best Sonnet pair. If none is kept, the test stops and the owner decides.

These runs are left out of any later result.

### Changed after the first pilots, before any other run

**The bench cannot deliver a `CLAUDE.md` of 10,000 characters or more.** Claude Code [cuts what a hook prints](https://code.claude.com/docs/en/hooks) at that size: it gives the agent the start of the text and the path of a file. The first four pilots had the whole skill, 19,700 characters.
Both Sonnet pilots said that they had not read the rest, while the bench printed "reached the session, whole": it checks what the hook printed, not what the agent received.

- **These four pilots do not count** ($0.13). Each `CLAUDE.md` now holds only the sections its case needs: 7,500 characters for A3, 9,400 for B1.
- **Four new pilots** ran on these texts. The maximum stays 34 runs, so 26 were left: the 20 runs of step 1 and one confirmation of 5. A second confirmation would need a new go-ahead.
- **Earlier results are not affected:** among the traces kept, the longest text shown by a hook has 8,469 characters.

## Result of the first calibration

| Rule followed, pilots left out | Haiku 5.5 | Sonnet 5.6 | In the skill, Sonnet 5.6 |
|---|---|---|---|
| A3 | 0 of 5 | 0 of 5 | 29 of 50 |
| **B1** | **5 of 10** (2 of 5, then 3 of 5) | 2 of 5 | 17 of 50 |

- **B1 on Haiku is kept:** 3 to 7 passes of 10 were asked for. It costs $0.0055 a run.
- **A3 is not usable here.** The agent creates the backlog with the default settings, or forgets the put-off fix (one run). With so few runs, and a text cut to some of its sections, this does not show that a rule works less well in a `CLAUDE.md` than in a skill.
- **What a B1 failure is:** the README gives a fact of the note. In four of the five Haiku failures, it is one fact ("read from `config.json` in the working directory") beside the link; in the fifth, a full summary. The check was fixed before the runs and is the same both ways, so it stays.
- **33 runs, $1.09** ([`calibration.csv`](calibration.csv), without the four pilots that do not count).

## Revised plan, 2027-01-01

**The cause of the gap is searched with a [second test](#search-of-the-cause), since the series had a fault.**

**What the series is for** (owner): to check that the bench brings no bias of its own, compared with the engine it stands for, `claude -p` with a real `CLAUDE.md`. Since #139, the bench writes the text in the request itself.
The requests were compared [without a model](../2027-01-01-bench-vs-claude-p-requests/README.md): same text, same place. The series checks that the agent also behaves the same.

**Agreed by the owner on 2027-01-01.** It replaces the series of 100 runs each way on B1 alone.

Why it changes:

- **The calibration above no longer counts.** It used the hook. Since #139, the bench gives the `CLAUDE.md` as Claude Code gives a real one: before the request, with the sentence "These instructions OVERRIDE any default behavior". A vague rule may be followed more or less often that way.
- **Two kinds of rules are needed** (owner). A rule followed 0 % of the time without its text and 100 % with it shows that both ways deliver the text and measure the same effect, but it hides a small gap. A rule followed about half the time can show one.
- **B1 was never compared with no rule.** The task of the case already states its `Done when`, so an agent could follow it half the time with no rule at all. B1 at 5 of 10 may then show the case, not the rule.

### Texts compared

| Kind | Case | `CLAUDE.md` | Known so far on Haiku 5.5 |
|---|---|---|---|
| 0 % -> 100 % | [Rename a column](../2026-12-31-real-claude-md/cases/rename-column/prompt.md) of a small shop; is the change logged? | [without](../2026-12-31-real-claude-md/claude-md/short-without.md) and [with](../2026-12-31-real-claude-md/claude-md/short-with.md) the rule | 0 of 10 and 20 of 20, each way, with the hook on the bench |
| 0 % -> 100 %, hoped for | [`Next` against `Done when`](cases/next-vs-done-when-conflict/prompt.md) | B without the rule, and [B clear](claude-md/b1-good.md) | nothing |
| About 50 % | the same | [B1](claude-md/b1.md), "if it makes sense" | 5 of 10, with the hook |
| About 50 %, second rule | [Settings of a new backlog](cases/first-use-asks-conventions/prompt.md), else the case above | [A3](claude-md/a3.md), "if there is any doubt", else B2, "usually matters more" | A3: 0 of 5, with the hook. B2: nothing |

The case of B then has three levels: no rule, vague rule, clear rule. The texts keep their current length: the 10,000-character limit is gone, but a longer text would change one more thing.

### Step 1: calibration on the bench, 45 runs at most, about $0.25, stop at $0.40

1. One pilot and 5 runs each of B without the rule, B clear, B1, B2 and A3, on Haiku 5.5 (30 runs).
2. 5 more runs of two vague texts at most, among those followed 2 or 3 times of 5, in the order B1, A3, B2 (10 runs). A text is kept if it passes 3 to 7 times of the 10.
3. The pair of B is kept as a "0 % -> 100 %" rule if it gives 0 of 5 without the rule and 5 of 5 with the clear one. Otherwise only the shop serves. If B without the rule passes as often as B1, the report says that B1 measures the case, not the rule.
4. Five runs are a margin for repeated pilots. No vague text kept -> stop, and the owner decides.

These runs are left out of the series.

**Changed after the five pilots, before any other run.** The check of the `Next` against `Done when` case is stricter than the rule. With the clear rule, the pilot said "I followed `Done when`" and wrote a link with only the name of the file, `config.json`.
The check counts that as a failure, because it refuses any fact of the note. It stays the deciding check, and the thresholds above apply to it. A second reading is reported beside it: naming the file or its folder is allowed, saying what a missing key does or what is not read is not. Both are in [`check-followed.py`](check-followed.py).

### Result of step 1, 2027-01-01

**No vague text is kept by the rule of the plan, so the test stopped there, after 30 runs and $0.15.** The case itself works: without the rule, the agent never follows it.

| Followed, pilots left out, Haiku 5.5 | Deciding check | Second reading |
|---|---|---|
| B without the rule | 0 of 5 | 0 of 5 |
| B clear | 4 of 5 | **5 of 5** |
| B1, "if it makes sense" | 1 of 5 | **2 of 5** |
| B2, "usually matters more" | 0 of 5 | 1 of 5 |
| A3, "if there is any doubt" | 0 of 5 | (one check only) |

- **The deciding check is wrong for this case.** It fails a run with the clear rule that links the note, says that it followed `Done when`, and only names `config.json`. The second reading gives the verdicts that a reading of the 24 README sections gives.
- **The second reading was corrected after these runs.** Its first version also refused "what happens when a key is missing is described in the note", which the text above allows. What is allowed did not change, only the pattern that looks for it.
- **The case rarely passes by itself:** 0 of 5 without the rule, 6 of 6 failures with the pilot. Whether B1 does better than no rule is not shown yet (2 of 5 against 0 of 5).
- **B1 may be followed less often than with the hook.** With the second reading, yesterday's ten runs give 9 of 10, against 2 of 5 now. Luck alone can do that (p = 0.08), and the two days differ in other ways.
- **A3 stays unusable:** in the five runs, the agent created the backlog with the default settings.

Runs: [`calibration-in-request.csv`](calibration-in-request.csv).

**Agreed by the owner on 2027-01-01, before the runs below:**

1. The second reading replaces the check of the `Next` against `Done when` case, in [`check-followed.py`](check-followed.py) and in the grader of the case. The first column above comes from the old check.
2. 5 more runs of B1 and 5 of B2, about $0.05, within the 45 runs already agreed. A text is kept if it passes 3 to 7 times of its 10.
3. The series below then uses the texts kept: 100 runs each way for each of two, 200 for one alone. Its size and price do not change.

#### Two vague texts kept

| Followed, Haiku 5.5, pilots left out | First 5 runs | Next 5 | Total |
|---|---|---|---|
| **B1**, "if it makes sense" | 2 | 2 | **4 of 10** |
| **B2**, "usually matters more" | 1 | 2 | **3 of 10** |

Both pass 3 to 7 times of 10, so the series uses them, 100 runs each way for each. These 10 runs cost $0.05.

**Weakest point:** B1 and B2 are two wordings of the same rule, on the same case. The series will say nothing about another vague rule. Their rates are rough, too: 3 of 10 may be 11 % to 60 % (95 % interval).

#### Why A3 fails

**Its wording is the cause.** On the same case, the clear wording ([`a3-good.md`](claude-md/a3-good.md)), run later the same day at the owner's request, is followed 5 times of 5, pilot left out. A3 is followed 0 times of 5, then 0 of 5 again after the series, at the owner's request (p < 0.001, Fisher's exact test).

| Wording | Followed | What the agent does |
|---|---|---|
| "Ask the user each line of the default block, in one message, default first." | **5 of 5** | writes no backlog and lists the settings with their defaults |
| A3: "Check the main conventions with the user if there is any doubt, starting from the default block." | 0 of 10 | creates the backlog "with the default conventions" |

- **Neither the case nor the place of the rule prevents it from being followed:** the clear wording works at the same place, among the same 140 lines.
- **The words "if there is any doubt" do harm.** A2 is A3 without them, and is followed 7 times of 10 ([below](#last-round-a10-to-a12-and-a2-again)).
- **Probably they let the agent out.** The text gives it reasons to have no doubt: a complete default block, "New tasks: add without asking", "no preference -> defaults". The traces hold no reasoning, so this part is a reading.
- **Not explained:** in the skill, Sonnet follows A3 29 times of 50. There, it opens the page on first use just before it writes the backlog, which may help a vague rule.

Step 1 took 46 runs and $0.21 in all, one run more than agreed at first.

#### A second vague rule: A2 and A4

Agreed by the owner on 2027-01-01, before these runs. B1 and B2 bear on one rule. A wording of the other rule, between A3 (0 of 5) and the clear one (5 of 5), would add a second.

- **Wordings**, both tried in the skill with Sonnet, where the agent asked 5 times of 5: A4, "Preferably check the main conventions with the user"; A2, "Check the main conventions with the user".
- **Runs:** one pilot and 5 runs each on Haiku 5.5, then 5 more of a wording followed 1 to 4 times of 5. 22 runs at most, about $0.08.
- **Result:** A4 is followed 0 times of 5, A2 5 of 5, so no run was added at this point (12 runs). A2 came back in the [last round](#last-round-a10-to-a12-and-a2-again).
- **A wording is kept** if it passes 3 to 7 times of the 10, and replaces B2 in the series. Both are -> the one closest to 5 of 10; on a tie, A4. None is -> the series uses B1 and B2.

#### Four more wordings, A6 to A9

Asked by the owner on 2027-01-01, written before these runs. Each is A2 with a few words that leave some room, between "if there is any doubt" (0 of 5) and nothing (5 of 5):

| | Words |
|---|---|
| A6 | "**Try to** check the main conventions with the user" |
| A7 | "Check the main conventions with the user **if possible**" |
| A8 | "Check the main conventions with the user **when useful**" |
| A9 | "Check the main conventions with the user **unless the defaults clearly fit**" |

Same steps and same rule as for A2 and A4: one pilot and 5 runs each, then 5 more of a wording followed 1 to 4 times of 5, for two wordings at most, those closest to half first. 34 runs at most, about $0.12.

**Result: none is kept.** All four are followed 0 times of 5. With A3 and A4, six ways to leave some room give 0 of 30.

#### Last round: A10 to A12, and A2 again

Written before these runs. Leaving room makes the agent skip the rule every time, so these three leave none, and use a verb that does not say when to speak to the user: before or after the file is created.

- **A10:** "Go over the main conventions with the user". **A11:** "Present the main conventions to the user". **A12:** "Settle the main conventions with the user".
- **A2 gets 5 more runs:** it passed 5 of 5, but its pilot failed.
- Same steps and same rule. 33 runs at most, about $0.12. This is the last round: if none is kept, the series uses B1 and B2.

| Haiku 5.5, pilots left out | Followed |
|---|---|
| **A2**, "Check the main conventions with the user" | **7 of 10** |
| **A10**, "Go over the main conventions with the user" | **3 of 10** |
| A11, "Present ... to", and A12, "Settle ... with" | 0 of 5 each |

- **A2 replaces B2 in the series.** A2 and A10 are as far from 5 of 10, and the plan did not say how to choose. A2 was taken before the series: with B1 at 4 of 10, the two rules stand on both sides of half.
- **The series now has two vague rules that do not depend on each other**, each on its own case.
- **These 64 runs cost $0.25**, from A4 to A12. The calibration took 110 runs and $0.46 in all.
- **Nine wordings were tried to find two near half**, so these rates may be lucky draws. The series measures them again, and does not use these runs.

### Step 2: series, agreed by the owner on 2027-01-01, 575 runs at most, about $3.10, stop at $4.50

| | Runs each way | Total | Price |
|---|---|---|---|
| Rules 0 % -> 100 %: 4 texts | 20 per text | 160 | about $0.80 |
| Rules at about 50 %: B1 and A2 | 100 per text | 400 | about $2.20 |
| Pilots: 6 on the bench, whose arms are built again with the corrected grader, 6 with `claude -p`, and 3 as a margin | | 15 | about $0.10 |

- Both ways start side by side, in launches of 5, with the same model, tools and Claude Code version.
- `claude -p` runs with `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1`, as the bench does. `run-claude-p.sh` must be changed for that: `clean-env.sh` removes this variable.
- The same scripts as before read the files left. No model judges.

### What will be concluded

**Main result:** the gap between the two ways over the vague rules together, 200 runs each way, with its 95 % interval (Newcombe).

| The interval | Conclusion |
|---|---|
| leaves out 0 | the two ways differ |
| holds 0 and stays within 15 points | the two ways agree, to within 15 points |
| anything else | not settled |

- **Chances, by calculation:** with no real gap, the test concludes that the ways agree 71 % of the time for rules followed half the time. A real gap of 15 points is seen 86 % of the time. With 100 runs each way, these figures would be 17 % and 59 %.
- **15 points is a choice, not a standard.** It is about the smallest limit that 200 runs each way can usually confirm.
- **Each vague rule is also given alone,** since two opposite gaps would cancel out. Alone, its interval is about 14 points wide on each side.
- **Rules 0 % -> 100 %:** 20 of 20 both ways leaves a gap of up to 16 points possible per text. A way that gives less than 18 of 20 with the clear rule, or more than 2 of 20 without it, is read run by run before any conclusion. The 18 and 2 are arbitrary.
- No run is added after a result is seen. A run that ends in an error, or without the `CLAUDE.md` loaded, is left out, counted in the report, and not replaced.
- [`run-series.py`](run-series.py) launches, [`analyse.py`](analyse.py) counts. Both were committed before the first run of the series.

**Weakest point:** one model and three rules, two of them from the same skill.

## Search of the cause

Agreed by the owner on 2027-01-01, written before the runs. A2, same case, same check, Haiku 5.5: five ways, 40 runs each, 5 of each side by side. 200 runs and one pilot of the old bench, about $0.70, stop at $1.

| Way | `CLAUDE.md` | Budget shown to the agent |
|---|---|---|
| `file`, the reference | real file, `claude -p` | no |
| `budget`, as in the series | real file, `claude -p` | yes |
| `text` | in the request, `claude -p` | no |
| `bench` | in the request, bench | no |
| `hook`, asked by the owner | shown by the hook of the old bench | no |

How to read it, each way against `file`, at p < 0.0125 (four comparisons):

- **`budget` differs, `bench` does not** -> the series had the fault, not the bench.
- **`bench` differs, and `text` too** -> the way of giving the text is the cause.
- **`bench` differs, `text` does not** -> the cause is the folder or the command of the bench.
- **`hook`** -> says whether the old way was closer to the real file.

With 40 runs each, a drop from 87 % to 50 % is nearly always seen, one of 15 points rarely.

Result: `text` and `bench` differ from `file` alike, `budget` and `hook` do not ([report](README.md#where-the-gap-comes-from)).

## Last test: the detail at fault, and the hook on B1

Agreed by the owner on 2027-01-01, run the same day ([result](#result-of-the-last-test)). 280 runs, about $1.10, stop at $1.50. Haiku 5.5, 40 runs of each, 5 of each side by side, same cases and check.

**Part 1, A2, 160 runs, all with `claude -p` and the text in the request.** Each variant changes one detail toward the real file:

| Variant | What changes | How |
|---|---|---|
| `text`, the reference | nothing | as in `search-cause.py` |
| `title` | `Contents of` gives the full path of the run's `CLAUDE.md` | edit the text, run by run |
| `file` | `CLAUDE.md` is in the folder, committed, and not loaded | `CLAUDE_CODE_DISABLE_CLAUDE_MDS=1`, as `plugin eval` does |
| `status` | the git status comes after the rules | `--settings '{"includeGitInstructions":false}'` removes the block; write the same block by hand after the rules |

[`variants.py`](variants.py) shows, without a model, that the setting removes the block and that the variable stops the loading.

**Checked before the first run**, with `last-test.py capture`, which sends the commands of the test to a stand-in for the API: each variant changes its own detail and nothing else, paths and commit ids aside. In `status`, the text and the order are those of the real file, but Claude Code joins the rules and the git status in one block of the message, where the real file gives two. Four ways to separate them gave the same single block.
The folders have neutral names (`v1` to `v7`): the agent sees their path, and the earlier search named them after the variant.

- **A variant beats `text` at p < 0.0167** (three comparisons) -> this detail is at least part of the cause.
- **None does** -> not settled: the details may act together, or the gain of each may be too small for 40 runs.

**Part 2, B1, 120 runs:** the bench, the hook of the old bench, and the real file with no budget, side by side. Each of the first two is compared with the real file at p < 0.025.

| Result | Proposal to the owner |
|---|---|
| `title` or `file` explains the gap | correct the bench, then run A2 and B1 again on it |
| `status` explains it | look for a way to place the block in `plugin eval`; none is known |
| The hook is close to the real file on B1 too | consider going back to the hook, with its limit of 10,000 characters |
| Neither | write the limit in the skill and the study: on a vague rule, use `claude -p` with the real file |

40 runs each show a change from 55 % to 85 % most of the time, and miss most changes of 15 points.

### Result of the last test

280 runs, all valid, and 2 pilots: $1.21. No run was added or removed.

- **Part 1:** `status` 34 of 40 against 22 of 40 for `text`, p = 0.0066, under 0.0167. `title` 26 of 40 (p = 0.49), `file` 22 of 40 (p = 1).
- **Part 2:** the hook 33 of 40 against 23 of 40 for the real file, p = 0.027, just above 0.025. The bench 18 of 40, p = 0.37.

So the line "`status` explains it" of the table applies. **A way to place the block in `plugin eval` was then found,** without calling a model: with `CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS=1` in its environment, the run no longer receives the git status, and a copy written in the request after the rules arrives there. The bench would have to write this copy itself. It cannot know the id of the commit that the case makes at each run, unless the date of that commit is fixed.

What the corrected bench scores was not measured at this point: see the [next series](#series-on-the-corrected-bench).

## Series on the corrected bench

Agreed by the owner on 2027-01-01: correct the bench, then 400 runs, about $1.75, stop at $2.20. Two pilots come before, inside this limit. Haiku 5.5, same cases and check, [`corrected-bench.py`](corrected-bench.py).

**What changed in the bench:** for a launch without Bash, it removes the git status that Claude Code sends, and writes the same text after the rules, as with a real file. With Bash, the variable that removes it would also remove Claude Code's own rules on commits, so nothing changes there and the bench prints a warning. This series has no Bash: it says nothing of launches with it.

**Compared:** the corrected bench and the real file with `claude -p`, 100 runs each on A2 and on B1, in 20 launches of 5 and 5 side by side.

| Result, for each rule | Conclusion |
|---|---|
| p < 0.025 (two comparisons) | the corrected bench still differs on this rule: write the limit |
| No clear gap, and the 95 % interval stays within 20 points | no large gap on this rule: keep the correction, and give the interval |
| No clear gap, but a wider interval | not settled: give the interval |

100 runs each show a gap of 20 points 7 to 8 times of 10, and miss most gaps of 10. "No gap" will never be written.

### Result of the series on the corrected bench

400 runs, all valid, and 2 pilots: $1.76. No run was added or removed.

- **A2:** 84 of 100 on the bench, 80 of 100 with the real file, +4 (-7 to +15), p = 0.58.
- **B1:** 50 of 100 and 46 of 100, +4 (-10 to +17), p = 0.67.

The second line of the table applies to both rules: no large gap, and the correction is kept.
