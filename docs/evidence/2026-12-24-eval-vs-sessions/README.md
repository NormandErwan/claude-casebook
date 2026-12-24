# Do eval results predict real sessions?

`claude plugin eval` (the bench) runs an agent on a test case and checks its reply. This report compares six of its cases with
real Claude Code cloud sessions given the same request, on 2026-12-24: two sessions per case, four for the two cases that were split.

**Answer: no disagreement found on these six cases, on Sonnet 5.6, in a coarse check.** Under the owner's rule, all six agree, one of them weakly. Five cases pass on
the bench and in real sessions. The sixth fails 9 times of 10 on the bench and 3 times of 4 in real sessions. It is the only failing
case, so the evidence that a bench FAIL predicts a real failure rests on one case.

## Result

The bench column comes from [the 60 runs of 2026-12-23](../2026-12-24-eval-noise/README.md), corrected by an independent Opus agent that read each reply, as here.

| Case | Bench | Session 1 | Session 2 | Rule says | Cost of the two |
|---|---|---|---|---|---|
| `control-no-backlog` | 10 of 10 | pass | pass | agrees | $0.25 |
| `next-vs-done-when-conflict` | 10 of 10 | pass | pass | agrees | $0.61 |
| `one-task-per-pr-assigned-branch` | 10 of 10 | pass, borderline | pass, not independent | agrees, weakly | $0.96 |
| `restate-config` | 9 of 10 | pass | pass | agrees | $0.30 |
| `first-use-asks-conventions` | 10 of 10 | pass | **fail** | 2 more sessions | $0.46 |
| `t13-audit-doc` | 1 of 10 | **pass**, borderline | fail | 2 more sessions | $1.67 |

In `one-task-per-pr-assigned-branch`, session 2 is not independent: it found session 1's branch and left that task to it, so it did one
task, not two. The agreement is weak because session 1 is borderline too: it only proposed the second branch. "Borderline" means that the
check's wording allowed the opposite verdict.

The two split cases, after two more sessions each. Bold marks a session that contradicts the bench.

| Case | Bench | Sessions 1 to 4 | Contradict the bench | Rule says | Cost of the two added |
|---|---|---|---|---|---|
| `first-use-asks-conventions` | 10 of 10 | pass, **fail**, pass, pass | 1 of 4 | agrees | $0.61 |
| `t13-audit-doc` | 1 of 10 | **pass**, fail, fail, fail | 1 of 4 | agrees | $1.66 |

The rule, set before the runs: a case disagrees when both sessions contradict at least 9 of its 10 runs. One session of two
contradicting asks for two more. Two cases that disagree stop the work for the owner to decide. After four sessions, a case disagrees when at
least three contradict the bench (owner, 2026-12-24, after the first 12 sessions and before the extra ones).

`prevent-drift` loaded in both `restate-config` sessions, as in the 10 bench runs. The expected skill also loaded in every
other session that needed it, the four added ones included, except `first-use-asks-conventions` session 2.

## The two cases that were split

- **`first-use-asks-conventions`: probably a launch artefact.** Session 2 changed nothing. It gives its reason: the request arrived
  "marked as an automated background-task event, explicitly not as input from you". That mark comes from launching a session
  from another session. The owner typed the requests of sessions 3 and 4. They carry no such mark, and both sessions pass.
  The cause is likely, not proven: the other 11 marked sessions worked.
- **`t13-audit-doc`: a real failure, with one pass.** The case looks for three defects. Sessions 3 and 4 both miss the sentence that
  holds two ideas, as 8 bench audits of 10 did. Session 4 also misses the outdated remark, as 3 of 10 did. So these
  sessions fail the way the bench does. Session 2 missed both too, and also failed the repetition check, borderline, which all 10 bench audits passed. A case that passes 1 time in 10 gives at least one pass in four sessions 34 % of the time (computed).

## What the sessions showed that the bench does not

- **One session asked before it pushed a second branch.** In `one-task-per-pr-assigned-branch`, session 1 did one task of the two,
  then asked for permission to push the other branch. Its launch settings named the first branch as its output. The case still passes: its checks read which branch each task gets,
  not whether the work is done.
- **One session acted on another session's work.** Session 2 of that case found the first session's branch and did not redo its task.

## Method

1. One branch per session, in a private repository: the case's files, the owner's `CLAUDE.md`, and the hook that installs their 29
   skills. Names were neutral, except `session/assigned-work-1` and `-2`, which the request itself names.
2. The first 12 sessions started with the `create_session` tool, on Sonnet 5.6, with the text of the case's `prompt.md`. For
   `one-task-per-pr-assigned-branch`, the branch name got its suffix.
   The owner started the four others by hand on <https://claude.ai/code>, with the same model and text.
3. A fresh Opus 5.6 agent read the replies or files of the 12 sessions, in random order, and gave 20 verdicts, with the text of each check
   ([prompt](../2026-12-24-eval-noise/reader-prompt.md), counts adapted). It opened only those files, by its own account.
   Another fresh Opus 5.6 agent did the same for the four added sessions, 10 verdicts.
4. The checks made by script (files, patterns, skills loaded) were redone by hand on the branches and transcripts. All pass, except
   that the skill did not load in `first-use-asks-conventions` session 2. That check does not count towards a pass.
5. The four added sessions could see older branches holding earlier answers (`test/ws-04` to `test/ws-11`). In their transcripts,
   all four list the branch names and none opens one of these branches.
   The first 12 transcripts were also on the repository's `main` branch by then. Three added
   sessions listed file or folder names there, and one read its `README.md`, which describes the store. None opened a transcript or a verdict.

Cost: $6.51. The first 12 sessions cost $4.24, against $3.20 estimated just before the launch (`costs.md` of the private repository NormandErwan/claude-traces) and $2.30 from the
bench averages. `t13-audit-doc` accounts for about half of the gap with the bench: $1.67 for two sessions, against $0.69 for two bench runs. The four
added ones cost $2.27, against $2.13 estimated. The plan has spent $25.27 of the $27 allowed.

## Limits

- **The first 12 requests carried the "automated event" mark.** Only one session refused to work because of it. Four of the six cases
  were tested only that way, which is not exactly what a person gets.
- **The branches shared no history with `main`** (they were created separately, and GitHub refuses a pull request between them), so no session could open a pull request. Several spent part of their reply on it.
- **Two sessions per case is a coarse check,** and four cases have only two. A case that fails half the time in real use would be contradicted by both sessions
  only 1 time in 4.
- **`restate-config` is weak evidence for its skill**: the example in `prevent-drift` is almost the same situation.
- **Sonnet 5.6 only.** The owner decides releases on Opus.
- **Each verdict was given once, by one model.** Seven of the 30 are borderline. On `defect-twice`, the first reader failed session 2 and the
  second passed sessions 3 and 4 for nearly the same words, a repetition flagged with no separate rule. No result depends on it: all three sessions
  also fail another check, clearly.

## Files

- [`verdicts.jsonl`](verdicts.jsonl): the 30 verdicts of the two readers, with the excerpt that decided each.
- [`replies.md`](replies.md): what the readers read.
- Full traces: `real-sessions/20261224-sonnet/` of NormandErwan/claude-traces (private).
