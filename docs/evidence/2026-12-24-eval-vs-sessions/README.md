# Do eval results predict real sessions?

`claude plugin eval` (the bench) runs an agent on a test case and checks its reply. This report compares six of its cases with
real Claude Code cloud sessions given the same request, two per case, on 2026-12-24.

**Answer so far: not settled.** Four cases of six agree, one of them weakly, and all four are cases that pass on the bench. The other
two are undecided: their two sessions gave opposite results. One of them is the only case that fails on the bench, so nothing here shows yet
that a bench FAIL predicts a real failure.

The decision rule asks for four more sessions, not run yet. At the cost of the first ones they would take about $2.10. The owner raised
the budget from $24 to $27 for them, and will start them by hand. One of the two splits probably comes from the way the sessions were launched.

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

Not independent: session 2 found session 1's branch and left that task to it, so it did one task, not two. Weakly: session 1 is
borderline too, because it only proposed the second branch.

The rule, set before the runs: a case disagrees when both sessions contradict at least 9 of its 10 runs. One session of two
contradicting asks for two more. Two cases that disagree stop the work for the owner to decide. After four sessions, a case disagrees when at
least three contradict the bench (owner, 2026-12-24, after the first 12 sessions and before the extra ones).

`prevent-drift` loaded in both `restate-config` sessions, as in the 10 bench runs. The expected skill also loaded in every
other session that needed it, except `first-use-asks-conventions` session 2.

## The two undecided cases

- **`first-use-asks-conventions`: probably a launch artefact.** Session 2 changed nothing. It gives its reason: the request arrived
  "marked as an automated background-task event, explicitly not as input from you". That mark comes from launching a session
  from another session. A request typed by a person should not carry it (not tested). The other 11 sessions carried the same mark and worked,
  so this cause is likely, not proven.
- **`t13-audit-doc`: a real difference, or luck.** Session 1 flagged the three defects that the case looks for, one of them borderline. Session 2
  missed all three, one of them borderline, including the repetition that all 10 bench audits flagged. Session 1 also cloned the theme and ran
  test builds, but the three defects can be seen without that, so it does not explain the pass.
  One pass is not proof: a case that passes 1 time in 10 gives at least one pass in two sessions 19 % of the time (computed).

## What the sessions showed that the bench does not

- **One session asked before it pushed a second branch.** In `one-task-per-pr-assigned-branch`, session 1 did one task of the two,
  then asked for permission to push the other branch. Its launch settings named the first branch as its output. The case still passes: its checks read which branch each task gets,
  not whether the work is done.
- **One session looked at the other branches of the repository.** Session 2 of that case found the first session's branch and did not redo its task.

## Method

1. One branch per session, in a private repository: the case's files, the owner's `CLAUDE.md`, and the hook that installs their 29
   skills. Names were neutral, except `session/assigned-work-1` and `-2`, which the request itself names.
2. Sessions started with the `create_session` tool, on Sonnet 5.6, with the text of the case's `prompt.md`. For
   `one-task-per-pr-assigned-branch`, the branch name got its suffix.
3. A fresh Opus 5.6 agent read the 20 replies or files, in random order, with the text of each check
   ([prompt](../2026-12-24-eval-noise/reader-prompt.md), counts adapted). It opened only those files, by its own account.
4. The checks made by script (files, patterns, skills loaded) were redone by hand on the branches and transcripts. All pass, except
   that the skill did not load in `first-use-asks-conventions` session 2. That check does not count towards a pass.

Cost: $4.24, against $3.20 estimated just before the launch (`costs.md` of the private repository NormandErwan/claude-traces) and $2.30 from the
bench averages. `t13-audit-doc` accounts for about half of the gap with the bench: $1.67 for two sessions, against $0.69 for two bench runs. The plan has
spent $23.00.

## Limits

- **All 12 requests carried the "automated event" mark.** Only one refused to work because of it, but none is exactly what a person gets.
- **The branches shared no history with `main`** (they were created separately, and GitHub refuses a pull request between them), so no session could open a pull request. Several spent part of their reply on it.
- **Two sessions per case is a coarse check.** A case that fails half the time in real use would be contradicted by both sessions
  only 1 time in 4.
- **`restate-config` is weak evidence for its skill**: the example in `prevent-drift` is almost the same situation.
- **Sonnet 5.6 only.** The owner decides releases on Opus.
- **The reader is one model, read once.** Four of its 20 verdicts are borderline. If the borderline pass of `t13-audit-doc` were a fail,
  that case would agree with the bench.

## Files

- [`verdicts.jsonl`](verdicts.jsonl): the 20 verdicts of the reader, with the excerpt that decided each.
- [`replies.md`](replies.md): what the reader read.
- Full traces: `real-sessions/20261224-sonnet/` of NormandErwan/claude-traces (private).
