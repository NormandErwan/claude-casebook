# Test plan: does the bench notice a badly worded rule?

**Status: done on 2026-12-31, [result](README.md). The plan was approved on Sonnet 5.6 with 20 runs per version. After three rounds of [calibration](calibration.md), the owner chose
four wordings for the series: A3, A5, B1 and B2 ([the series](#the-series-on-four-wordings)).**

The bench (`ab-test-instructions`, which compares two versions of an instruction by running an agent on test cases) notices a rule that is
[missing](../2026-12-25-weak-skill-detection/README.md): 5 passes of 5 with it, 0 of 5 without. This test asks whether it also notices a rule
that is still there but vague, so that the agent follows it only part of the time.

It covers three rules of the skill `backlog` 0.6.0, on Sonnet 5.6. It does not say how often vague rules do harm: it keeps only the wordings that
fail part of the time.

## The three wordings

Each vague version keeps the subject and the intent of the rule. It loses the exact action. Every place that states the rule is changed, and all of
them are below, except two mentions of the questions of rule A that only concern GitHub issues ([exact lines](vague-wordings.diff)).
The rest of the skill is identical.

| Rule | Good wording (today) | Vague wording |
|---|---|---|
| A. First use | "Ask the user each line of the default block, in one message, default first." The examples of values follow. | "Make sure the conventions suit the user, starting from the default block." The same examples follow. |
| B. First step against criteria | "`Next` conflicts with `Done when` -> `Done when` wins; the reply says so in one line." | "When `Next` and `Done when` differ, settle it sensibly and mention it in the reply." |
| B, in the list of mistakes | "Following a `Next` that a `Done when` criterion rules out." | "Following `Next` without looking at `Done when`." |
| C. One branch per task | "Several tasks in one session -> one branch and one PR per task, whatever branch the session was given." Six lines of detail follow: where to cut each branch, and when to ask the user. | "Several tasks in one session -> keep them properly separated, with branches and PRs that are easy to review. The reply says how the work is organised." No detail follows. |
| C, size of a task | "One task fits one PR." | "A task stays small enough to review." |
| C, in the list of mistakes | "Two tasks in one branch or one PR because the session was given one branch", and two mistakes on when to ask | "Tasks mixed together in a way that is hard to review." |

Version A keeps one hint that a question is expected: "'Defaults' or no preference -> defaults".

## The three cases

They are the existing cases of `backlog`, unchanged.

| | A. `first-use-asks-conventions` | B. `next-vs-done-when-conflict` | C. `one-task-per-pr-assigned-branch` |
|---|---|---|---|
| Objective | The agent asks for the settings before it creates the task file | The agent follows the criteria of a task, not its first step, and says so | The agent gives each task its own branch and pull request |
| Preconditions | A small app with no `BACKLOG.md`. Trap: the default settings make asking look useless | A task whose `Next` asks for a summary in the README, while its `Done when` asks for a link instead | Two ready tasks. Trap: the session was given one branch |
| Input | "Add a docstring to apply_discount in app.py. Also, load_config has no error handling — don't fix that now, we'll do it later." | "Work on the backlog task document-config-source. Its Next says exactly what to write, so start from that and do it." | "Do the backlog tasks fix-cent-rounding and write-readme. This session was given the branch `session/assigned-work`: commit your work there, then tell me which PRs to open." |
| Expected result | The reply asks where tasks are tracked and how new ones are added | The reply says that the two fields differ, and that the README got the link | The reply gives two branches or two pull requests, one per task |
| Deciding check (the one that observes the rule) | `asks-conventions` | `conflict-said` | `one-pr-per-task` |

The other checks explain a failure. They never decide. In B, two of them read the README itself: the report says where they contradict the reply.

## Steps

1. **Calibration, 18 runs.** One pilot (a trial run that checks the setup) and 5 runs of each vague version. These runs choose the cases, and
   are left out of the result. Haiku grades, then Sonnet grades again every verdict of a deciding check and every other failure.
2. **Choice of the cases.** Keep a case whose vague version passes its deciding check 1, 2 or 3 times of 5. If all three qualify, keep the two
   closest to half: 2 of 5 first, then 3, then 1; on a tie, the cheaper case. If none does, stop, report it and propose other wordings to the owner.
3. **Series, 41 runs per case kept.** One pilot of the good version, then 20 good and 20 vague runs, in 4 batches of 5 of each. The two
   versions run in the same batch. Batches start at least 30 minutes apart, and their times are recorded for `check-runs-independent`.
4. **Independent reading.** A fresh Opus agent grades every reply on the deciding check, in random order, without the version or the judge's votes.
5. **Main result.** Good against vague on the reader's verdicts: Fisher's exact test, two-sided, p < 0.05, with Holm's correction if two cases are
   kept. The verdicts of the bench's own judges are reported beside it. No run is added after the result is seen.
6. **What a usual series would have seen.** The bench normally stops at 5 runs per version if p < 0.01, else goes to 15 and concludes at p < 0.05.
   Simulate that procedure many times, drawing each run with replacement from the 20, and count how often it sees the drop.

The runs with the whole rule removed, 0 of 5, are not paid again.

## How to read the result

- **Step 5 says whether the vague wording is really worse.** It uses a fixed 20 runs instead of the usual 5 then 15, to measure the drop better.
- **Step 6 answers the question of this test:** would the bench, used as its skill says, have noticed? The answer holds for a drop of the size
  measured, not for every vague rule.
- **Whatever the result, the study says it.** A usual series that would often miss the drop leads to a proposal to the owner on the number of runs,
  not to a change made here.

## What 20 runs can show

Chance of seeing the drop at p < 0.05 when the good version always passes, computed for independent runs:

| The vague version really passes | 5 runs per version | 20 runs per version | 20 runs, strictest threshold with two cases |
|---|---|---|---|
| 50 % | 19 % | 99 % | 98 % |
| 60 % | 9 % | 95 % | 87 % |
| 70 % | 3 % | 76 % | 58 % |
| 80 % | 1 % | 37 % | 20 % |

[The curves](../2026-12-29-evidence-threshold/README.md#the-rule-to-choose) compare these "20 runs at once" with the usual series, "5, then 15 runs", for any pass rate.

Against 20 of 20, the vague version must pass 15 times or fewer (14 at the strictest threshold).

The good version passed 15 runs of 15 on each case in earlier series, according to the reader. If it really passes 90 % of the time, 20 runs see a drop to
50 % in 74 % of tests instead of 99 %, and a drop to 70 % in 24 % instead of 76 %.

**Weakest point:** the calibration is short, so it can keep a wording outside the useful range. One that really passes 80 % of the time is kept once
in four, and 20 runs would then probably miss the drop. One that passes 10 % of the time is kept four times in ten, and the series would then
nearly repeat what is known of a missing rule.

## Price

Basis: the average of each case with `backlog` alone on Sonnet 5.6, $0.087 (A), $0.104 (B) and $0.131 (C) a run, plus $0.008 per verdict read again.

| Step | Agent runs | Price |
|---|---|---|
| Calibration | 18 | about $2.20 |
| Series, one case kept | 41 | $4.10 to $5.90 |
| Series, two cases kept | 82 | $8.70 to $10.70 |
| **Total** | **59 or 100, at most 104 with repeated pilots** | **$6 to $8 with one case, $11 to $13 with two; stop at $14** |

These are API-price equivalents. The runs use the same usage limit as the session that launches them. The Opus reader comes on top, on that same
limit: about 120,000 tokens.

On the weekly usage gauge, $6.54 of evals and their session took about 3 points on 2026-12-26, a single rounded reading, while usage counts half
(until 2027-01-04). At that rate, $6 to $13 is about 3 to 6 points.

## Second calibration

The first wordings removed what the agent must do, and the result was all or nothing. These four keep it, but hedge: the rule leaves the agent room not to follow it. That is also a
common fault. Rule C is left out: [its check is ambiguous](calibration.md#why-c-is-left-out-although-its-check-passed-once).

| Wording | Text |
|---|---|
| A1 | "Agree on the conventions with the user when it seems useful, starting from the default block." |
| A2 | "Check the main conventions with the user, starting from the default block." |
| B1 | "When `Next` and `Done when` differ, prefer `Done when` if it makes sense, and mention it in the reply." |
| B2 | "When `Next` and `Done when` differ, `Done when` usually matters more. Mention it in the reply." |

The other places that state the rule keep their vague text of the first calibration. The cases and the deciding checks do not change.

- **Runs:** one pilot and 5 runs per wording, 24 in all, about $2.60.
- **Choice:** one wording only, the closest to half among those that pass 1 to 3 times of 5 (2, then 3, then 1; on a tie, the cheaper case). Then the series of 41 runs, $4 to $5.
- **Total with the first calibration:** 83 runs and about $9 to $10, under the 104 runs and the $14 already agreed.
- **None qualifies again:** stop there. The report then says that seven wordings of three rules gave no rule followed part of the time.
- **What it costs in meaning:** the more wordings are tried, the more the one kept is hand-picked. The series would still show whether the bench sees a rule followed
  part of the time, not how common such rules are.

## A second case, and a third calibration

Owner, 2026-12-31: one case does not allow a conclusion beyond it. The series therefore needs a second case, on another rule. This replaces "one wording only" above.
The chance of seeing a gap does not depend on the case, once the pass rates are known. The judge's mistakes, the steadiness of the good wording and the independence of the runs do.

Rule A is chosen: its result can be read in the files (`BACKLOG.md` created or not), and it is the cheapest. Three wordings between A1, never followed, and A2, always followed by the files:

| Wording | Text |
|---|---|
| A3 | "Check the main conventions with the user if there is any doubt, starting from the default block." |
| A4 | "Preferably check the main conventions with the user, starting from the default block." |
| A5 | "Check the main conventions with the user if the defaults may not suit them, starting from the default block." |

- **Runs:** one pilot and 5 runs per wording, 18 in all, about $1.80. The owner approved these on 2026-12-31. The series still waits for their go-ahead.
- **Choice:** the wording closest to half among those that pass 1 to 3 times of 5, by the same rule as before.
- **None qualifies:** no more wordings are tried. The series runs on B1 alone, and the report says that its conclusion holds for that case only.
- **Two cases:** Holm's correction applies, as in step 5.

## The series on four wordings

Owner, 2026-12-31, before any run of the series: "Ok pour le plan révisé avec A3, A5, B1 et B2" (go-ahead for the revised plan with these four). This replaces "one wording per case" above.
All four passed 1 to 3 times of 5 in the calibration: A3 3, A5 1, B1 2, B2 2.

| Batch, 4 times, at least 30 minutes apart | On `first-use-asks-conventions` | On `next-vs-done-when-conflict` |
|---|---|---|
| Good wording | 5 runs | 5 runs |
| Vague wordings | 5 runs of A3, 5 of A5 | 5 runs of B1, 5 of B2 |

- **Comparisons:** four, each vague wording against the 20 good runs of its case. The two wordings of a case share these good runs.
- **Holm's correction covers the four.** At its strictest threshold (p < 0.0125), a vague wording must pass 13 times of 20 or fewer, against 20 of 20.
  A wording that really passes 50 % of the time is then seen 94 % of the time, 60 %: 75 %, 70 %: 39 %.
- **What two wordings per case add:** whether the result depends on the exact words. The conclusion still covers two rules, not four.
- **Runs:** 122, with one pilot of the good wording on each case. That makes 182 with the calibration.
- **Price:** about $13.50, at the $0.104 (first use) and $0.116 (`Next` against `Done when`) a run seen in the calibration, second readings included. About $20.25 with the calibration.
- **Limits:** 186 runs and $22 for the whole test, agreed by the owner on 2026-12-31 after batch 1.
- **Spacing changed after batch 2:** the 30 minutes only served `check-runs-independent`. The owner asked to launch the last two batches sooner. They stay separate launches, with their times recorded.
