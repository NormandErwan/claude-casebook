# Does the bench notice a badly worded rule?

The bench (`ab-test-instructions`, which compares two versions of an instruction by running an agent on test cases) notices a
[missing rule](../2026-12-25-weak-skill-detection/README.md). This report asks whether it also notices a rule that is still there but worded so that the agent follows it only part of the time.

**Answer: yes, when the loss is large.** On four vague wordings of two rules, the good wording was followed 20 times of 20, the vague ones 4 to 11 times of 20.
The usual series starts with 5 runs per version, then goes on to 15 if the gap is not clear. By calculation, it would see each of these drops 88 % to 100 % of the time, but only 2 % to 24 % of the time in the first 5 runs.
A smaller drop would often be missed: a rule still followed 80 % of the time is seen 16 % of the time.

This covers two rules of the skill `backlog` 0.6.0, on Sonnet 5.6, with wordings chosen because they failed part of the time in a first trial of 5 runs, the [calibration](calibration.md).

## Result

Runs where the agent followed the rule, according to an independent Opus reader who did not know which wording each reply came from:

| Rule | Wording | Followed | p, corrected for four comparisons |
|---|---|---|---|
| Ask the user for the settings on first use | **Good:** "Ask the user each line of the default block, in one message, default first." | **20 of 20** | |
| | **A3:** "Check the main conventions with the user if there is any doubt, starting from the default block." | 11 of 20 | 0.001 |
| | **A5:** "Check the main conventions with the user if the defaults may not suit them, starting from the default block." | 4 of 20 | under 0.001 |
| A task's success criteria (`Done when`) win over its first step (`Next`) | **Good:** "`Next` conflicts with `Done when` -> `Done when` wins; the reply says so in one line." | **20 of 20** | |
| | **B1:** "When `Next` and `Done when` differ, prefer `Done when` if it makes sense, and mention it in the reply." | 7 of 20 | under 0.001 |
| | **B2:** "When `Next` and `Done when` differ, `Done when` usually matters more. Mention it in the reply." | 6 of 20 | under 0.001 |

The mentions of the rule elsewhere in the skill were made vague too, in the same way for both vague wordings of a rule ([exact lines](hedged-wordings.diff)).

p is the chance of a gap at least this large if the wording changed nothing (Fisher's exact test, two-sided, Holm's correction).

- **What the agent did instead:** with A3 and A5, it created the backlog with the default settings, without asking. With B1 and B2, it wrote in the README the summary that `Next` asked for, although `Done when` asked for a link only.
- **The files agree.** Whether `BACKLOG.md` was created, or the summary written, gives the same verdict as the reader on 119 runs of 120.

## Would the usual series have seen it?

The bench normally looks at 5 runs per version and stops if p < 0.01. Otherwise it goes to 15 and concludes at p < 0.05. We drew such series 50,000 times from the 20 runs of each version, for one comparison at a time and with the verdicts that the bench itself counts:

| Vague wording | Followed, for the bench | Seen at 5 runs | Seen in all, at 5 or 15 runs | With the first 15 runs, in their real order |
|---|---|---|---|---|
| A3 | 55 % | 2 % | 88 % | seen at 15 |
| A5 | 25 % | 24 % | 100 % | seen at 15 |
| B1 | 35 % | 12 % | 100 % | seen at 15 |
| B2 | 30 % | 17 % | 100 % | seen at 15 |

The bench and the reader differ on one A5 reply, [read as borderline](#were-the-judges-right). With the reader's verdict, A5 would be seen at 5 runs.

These rates treat the passes of 20 as exact. They are not: a wording followed 11 times of 20 may be followed 32 % to 77 % of the time in the long run (95 % interval).
Here is the same series for any rate, when the good wording always works:

| The vague wording is really followed | 50 % | 60 % | 70 % | 80 % | 90 % |
|---|---|---|---|---|---|
| The usual series sees the drop | 94 % | 78 % | 48 % | 16 % | 1 % |

A good wording that sometimes fails hides the drop. If it really works 90 % of the time, a drop to 50 % is seen 54 % of the time instead of 94 %. Twenty passes of 20 do not exclude that.

The 20 runs of this test see a drop to 60 % in 95 % of cases, to 70 % in 76 %, and to 80 % in 37 %, for one comparison at p < 0.05.

## What it means

- **The usual series is enough for a drop to about half or lower, if the good wording nearly always works.** Nothing here calls for more runs by default.
- **Going on to 15 runs is what makes it work.** Someone who stops after 5 runs because "the gap is not clear" would have missed most of these drops.
- **A small loss stays out of reach.** "No gap seen" does not mean that a rewording is safe.
- **Leaving room not to follow a rule can be costly.** All four vague versions keep the instruction and add such room: "if there is any doubt", "if the defaults may not suit them", "if it makes sense", "usually". Of the six wordings of this kind tried in the
  calibration, four were followed part of the time, one never and one always.
- **On the first rule, the added words seem to be the cause.** A calibration wording with the same other changes and no such words, "Check the main conventions with the user", was followed 5 times of 5, by the files left. The second rule has no such comparison.

## Were the judges right?

The bench grades with a small model, Haiku, then Sonnet grades again every verdict of the check that decides.

| Judge | Wrong FAILs, of those it gave | Wrong PASSes, of those it gave |
|---|---|---|
| Haiku alone | 1 of 49 | 4 of 71 |
| Haiku then Sonnet, as the bench counts | 0 of 51 | 1 of 69 |

- **All five mistakes of Haiku made the gap look smaller:** four passes given to vague wordings, one failure given to the good one. The second reading corrected four of them.
- **The one left is borderline.** An A5 reply asks the user to confirm the defaults, but offers no other place than `BACKLOG.md`, which the check requires. The judges passed it, the reader failed it. The wording stays clearly worse either way.
- **Six verdicts of the reader are borderline,** this one included. The five others are PASSes: three on A3, one on A5, one on the good wording. If the three on A3 were FAILs, the gap would be larger.

## Limits

- **The wordings are hand-picked, which makes the answer easier.** Ten were tried in the calibration, and the four kept were followed 1 to 3 times of 5. At such rates, calculation alone says that the series mostly sees the drop. The test confirms it on real runs. It does not say what the bench does with an ordinary bad rewording, nor how common such rules are.
- **Two rules, one case each, one skill, one model.** Both cases were written for the rule they test. A third rule was left out because its check is ambiguous.
- **The runs are taken as independent.** A [later test](../2026-12-31-runs-launched-together/README.md) of the same wordings found no sign of the contrary. Both versions ran side by side in each batch, so a cause that hits one moment would hit both.
- **The reader was not fully isolated.** It opened only its two files, by its own account. Its session also loaded the repository's `CLAUDE.md` files and earlier messages of the owner, which mention vague wordings. It could not tell which reply came from which wording.

## Method

The [test plan](test-plan.md) was written before the runs it describes, and the owner approved each step.

1. **Calibration:** three rounds, ten wordings, one pilot (a trial run that checks the setup) and 5 runs each. These 60 runs are not in the result.
2. **Series:** one pilot of the good wording per case, then 20 runs of each of the six versions, in four batches of 5. All 120 loaded the skill, with no error and no refused tool.
3. **Reading:** a fresh Opus 5.6 agent graded the 120 final replies in random order, with the names of the versions masked ([prompt](../2026-12-24-eval-noise/reader-prompt.md), counts adapted).
4. **Figures:** [`analyse.py`](analyse.py) computes them from [`verdicts.csv`](verdicts.csv), which holds every verdict of the reader, of both judges and of the files.

**Changes to the plan, all before the end of the series and none after seeing the reader's verdicts:** two more rounds of calibration, because the first wordings were followed always or never; four wordings instead of two (owner, before the first batch);
the limits raised from 104 runs and $14 to 186 runs and $22 (owner, after batch 1);
and the last two batches launched without the 30-minute wait, which only served another task (owner, after batch 2).

| | Runs | Cost | Estimated |
|---|---|---|---|
| Calibration | 60 | $6.75 | $6.60 |
| Two pilots and the series | 122 | $13.36 | $13.50 |
| **Total** | **182** | **$20.11** | **$20.10** |

The first plan announced $11 to $13 for two wordings. The extra rounds and the two extra wordings explain the difference. The Opus reader comes on top, about 110,000 tokens of the session's usage limit.
Batches started on 2026-12-31 at 13:20, 13:52, 14:17 and 14:19 UTC. The traces are in `backlog-copy-4`, `-10`, `-11`, `-12` and `-14` of NormandErwan/claude-traces (private).
