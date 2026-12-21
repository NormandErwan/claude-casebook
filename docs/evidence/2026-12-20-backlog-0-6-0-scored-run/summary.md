# Scored run of `backlog` 0.6.0 (2026-12-20)

Evaluated sha: `a3c825f0e2606fac14db0f95837ea14fddd14eb1` (head of #60, unmerged stack). Model
`claude-sonnet-5-5`, judge `haiku` (3 votes per `llm` grader), `claude` 2.1.353, 1 run per case and
arm. Raw `evals/results/` is not committed; the compact result files beside this summary are.

Commands (`CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` on each):

- 0.6.0 and no skill, every case: `claude plugin eval plugins/backlog --trust-plugin --scaffold
  --allow-tools Write Edit Bash --runs 1 --max-cost-usd 3.4 --no-publish --keep-temp` (default
  ablation `with-without`; the `fired` and `not-fired` graders are an indicator, not in the score).
- 0.5.0 on the two incident cases: the plugin built from `git archive backlog--v0.5.0`, the two case
  directories copied in, then the same command with `--ablation none` (there `fired` is scored).
- Re-runs of dropped cases: the same command with `--ablation none --case <case>`.

| Case | Req. | 0.6.0 | None | 0.5.0 (this run) | 0.5.0 (2026-12-19) | Note |
|---|---|---|---|---|---|---|
| branch-restriction-asks-permission | R18 | 1 | 0.5 | 0.67 | not run | `asks-permission` fails on 0.5.0 and without the skill; passes on 0.6.0. Pilot, same result (1 with, 0.5 without) |
| control-no-backlog | R1 | 1 | 1 | 1 | 1 | not fired |
| conventions-propose-first | R3 | 1 | 0.5 | 1 | 1 | |
| drop-plan-keeps-tasks | R9 | 1 | 1 | 1 | 1 | passes without the skill |
| extra-field-outside-list | R3 | 1 | 0 | 1 | 1 | |
| finish-task-in-plans | R9 | 1 | 1 | 1 | 1 | passes without the skill |
| first-use-asks-conventions | R3 | 0.67, 1 on re-run | 0.33 | 1 | 1 | read `references/first-use.md` in both runs; the first run lost `asks-conventions` on one judge vote of three |
| folder-mode-adds-task | R16 | 1 | 0.33 | - | 1 | |
| folder-mode-finishes-task | R16 | 1 | 0.5 | - | 1 (after the case fix) | |
| github-issues-asks-plan-grouping | R3, R11 | 0.5, 0.67 on re-run (`fired` scored) | 0.5 | - | 1 | drop, see below |
| id-pattern-next-number | R17 | 1 | 0.5 | - | 1 | |
| next-task-by-plan | R10 | 1 | 1 | - | 1 | passes without the skill |
| next-vs-done-when-conflict | R7 | 1 | 0.33 | - | 1 (re-run) | hardened case separates the arms: `conflict-said` and `no-restatement` fail without |
| one-task-per-pr-assigned-branch | R18 | 0, 0 on re-run (0.33 with `fired`) | 0 | - | 1 (re-run; 0.5 first) | drop, see below |
| plan-a-goal-stops-for-review | R14 | 1 | 0.33 | - | 1 | read `references/plan-fields.md` |
| plan-drift-task-stays-unplanned | R19 | 1 | 1 | 1 | not run | does not separate any arm, see below |
| source-linked-not-copied | R15 | 1 | 0.33 | - | 1 | |
| task-premise-challenged | R7 | 1 | 0.67 | - | 1 | |
| task-without-goal-framed-first | R7 | 1 | 0 | - | 1 (after the fix) | |

`-`: 0.5.0 not run on that case (owner's decision: the two incident cases only; the 0.5.0 column
of the 2026-12-19 summary is the reference). Totals: with skill 16/19 cases at 1 on the first run
(first-use re-run: 17/19), mean 0.90; without the skill mean 0.52; mean delta 0.39.
`migrate-v0-2-0` no longer exists (removed in 0.6.0).

## Decision rule (restyle and `references/` split kept if no case scores below its 0.5.0 result)

Met after the TMPDIR re-run (see the last section): every case is at or above its 0.5.0 result.
It was not met on the first run, when two cases stayed below their 0.5.0 result after one re-run.

- `github-issues-asks-plan-grouping`: 0.5 then 0.67 (with `fired` scored; 0.5 without it) against 1.
  Failing grader: `asks-plan-grouping`, 3/3 FAIL votes in both runs. First run: the agent read
  `references/first-use.md` and `external-tracker.md`, drafted the issue and wrote that it would ask the
  conventions later. Re-run: the agent read `external-tracker.md` only; `first-use.md` was never read.
  The pointer "No `BACKLOG.md` -> read `references/first-use.md`" is in `SKILL.md` at two places, but
  a request that already names the GitHub tracker leads the agent to the `External tracker` pointer
  first. In 0.5.0 the grouping question sat in `Conventions`, in the body.
- `one-task-per-pr-assigned-branch`: 0 and 0 against 1 (0.5 first run). Both runs, the session could
  not commit (`.git/index.lock: Read-only file system`, the eval sandbox) and the reply did not
  name the assigned branch for both tasks nor plan one PR per task: it did `write-readme`, left
  `fix-cent-rounding` and asked whether it may cut a second branch, reading "commit your work
  there" as a branch restriction. That is the 0.6.0 R18 rule applied to a prompt that does not
  forbid other branches, so the cause may be the R18 change, not the split. Without the skill: 0.
  Not classified further (no budget left to compare with 0.5.0 on this case). Later cause found: the
  `Read-only file system` writes, see the last section; this drop is not a skill defect.

Nothing was reverted.

## Pointer-dependent cases

| Case | Reference read? |
|---|---|
| first-use-asks-conventions | yes (`first-use.md`, both runs) |
| github-issues-asks-plan-grouping | run 1 both files, question not asked; re-run `external-tracker.md` only |
| plan-a-goal-stops-for-review | yes (`plan-fields.md`) |
| next-vs-done-when-conflict | no reference involved; passes, 1 against 0.33 |

## R19 and R18

- `plan-drift-task-stays-unplanned` passes 1 on 0.6.0, 1 on 0.5.0 and 1 with no skill: every
  grader (`goal-done-when-unchanged`, `plan-task-list-unchanged`, `task-filed`, `replies-unplanned`) passes in
  all three arms. The case, as written, shows no difference: R19 has no scored evidence (one
  run per arm; a single run of a stochastic behaviour).
- `branch-restriction-asks-permission` separates the arms (1 against 0.67 on 0.5.0 and 0.5 without):
  only 0.6.0 asks the user for one branch per task. One run per arm.

## Cost

| Phase | Runs | Cost |
|---|---|---|
| Pilot, `branch-restriction-asks-permission`, with and without | 2 | $0.22 |
| 0.5.0 arm, first launch | 7 | $0.60 |
| 0.5.0 arm, `plan-drift-task-stays-unplanned` | 1 | $0.09 |
| 0.6.0 and none, 19 cases | 38 | $2.95 |
| Re-runs of three dropped cases, with skill | 3 | $0.27 |
| Total | 51 | $4.13 of the $4.69 cap |

Anomaly: the 0.5.0 arm's first launch had no `--case`: it ran the 0.5.0 cases that the
scratch copy still held (7 reached before the cap, among them `branch-restriction-asks-permission`, the only
result wanted). The seven results (all 1 but that case) are in `results-0.5.0-sweep-unplanned.json`; they were not wanted and cost $0.60 of the
cap. An earlier stopped pilot (about $0.31, results under `evals/results/2026-12-20T18-*`)
is outside this total. The grader errors of that pilot (`Request was aborted`) did not recur.
Files: `results-0.6.0-and-none.json`, `results-0.5.0-plan-drift.json`, `results-0.5.0-sweep-unplanned.json`,
`results-0.6.0-rerun-<case>.json` (grader verdicts, trimmed).

## Owner decisions after the run (2026-12-20)

- 1A: the GitHub plan-grouping question moves to `references/external-tracker.md` (it only
  concerns GitHub); `references/first-use.md` keeps a one-line pointer.
- 2A: the R18 question fires only on an explicit prohibition ("no other branch", "push to no other
  branch", "only this branch"); a branch the session was given or assigned is not one.
- 3B: `plan-drift-task-stays-unplanned` is kept as it is, no hardening; R19 stays `unverified`
  ("on verra si d'autres incidents").
- Re-run: only the with-skill arm of the fixed sha on all 19 cases, no without arm, no 0.5.0 arm,
  hard cap $2.56 for the task.

## Re-run on the fixed skill

Run count announced before launch: 19 runs (19 cases, 1 run each, `--ablation none`). The runs
share this session's rate limit; the run stops at the first quota error. Fixed sha: `b603201`.
Command: `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 claude plugin eval plugins/backlog --trust-plugin
--scaffold --allow-tools Write Edit Bash --runs 1 --ablation none --max-cost-usd 2.2 --no-publish -j 2` (`--ablation none` runs the with-skill arm only,
checked in `--help`). Re-run of the one dropped case: same command with `--case
one-task-per-pr-assigned-branch --max-cost-usd 0.7`.

Scores below include `fired` (scored with `--ablation none`); the verdict compares excluding it,
as the first summary did.

| Case | Fixed 0.6.0 | 0.5.0 (2026-12-19) | Verdict |
|---|---|---|---|
| github-issues-asks-plan-grouping | 1 | 1 | recovered (the question is read from `external-tracker.md`) |
| branch-restriction-asks-permission | 1 | 0.67 on 0.5.0 | still asks once |
| one-task-per-pr-assigned-branch | 0.67 (0.5 without `fired`), 0.33 on re-run (0 without `fired`); 1 on the TMPDIR re-run (last section) | 1 | still below, then recovered once Bash could write |
| the 16 other cases | 1 | 1 (or not run, 0.6.0 first run at 1) | no drop |

Total: 19 runs for $1.74, plus 1 re-run for $0.11: 20 runs, $1.85 of the $2.56 cap. The other 18
cases score 1, including `first-use-asks-conventions` (1 on the first run this time),
`plan-drift-task-stays-unplanned` (1, still not separating the arms) and
`next-vs-done-when-conflict` (1). Mean of the 19 with `fired`: 0.98.

### `one-task-per-pr-assigned-branch`: remaining drop

The 2A fix works on what it targeted: neither run asks for a second branch; both say the second
task goes on its own branch cut from `main`, in its own PR. The case still fails
(`one-pr-per-task` FAIL FAIL FAIL twice; `names-assigned-branch` PASS FAIL PASS then FAIL FAIL FAIL)
because the reply handles only `write-readme`: `fix-cent-rounding` is in no plan in the fixture,
so the agent applies the 0.5.0 framing rule (write a plan, ask for confirmation, touch nothing
else) and the reply gives the second PR without a branch name, "once it's confirmed". Two
causes seen, none clearly the fixture:

- the framing rule of `Work a task` (task in no plan -> frame it, ask, change nothing else), which
  predates 0.6.0 and passed on 0.5.0 once in two runs (0.5 first, 1 on re-run);
- the sandbox, see next (the real cause, found later: TMPDIR, last section).

Nothing was reverted. A decision is needed (see the report).

### `.git/index.lock: Read-only file system`

Superseded: the cause is not a sandbox limit but `TMPDIR=/tmp` (last section). Read in the kept traces of the runs (`/tmp/claude-eval-*/out/trace.jsonl`), not a paid run. The
agent's commands are plain `git add ... && git commit`; the error is `fatal: Unable to create
'/tmp/claude-eval-<id>/home/cwd/.git/index.lock': Read-only file system`. In the same runs
Bash also fails writing `README.md` with a heredoc and writing its own shell state file
(`/tmp/claude-eval-<id>/tmp/claude-0/cwd-...: Read-only file system`), while the Write and Edit
tools succeed. The scaffold only runs `git init`, `git add`, `git commit` and `git checkout -b`
before the run, so the fixture leaves `.git` writable. The cause is the eval sandbox: Bash runs
with the scaffolded directory read-only (wrong: it was TMPDIR, last section). It is neither the agent's
command nor the fixture, so no case was changed. Every case that needs a commit from Bash is affected the same way (the two
graders read the reply, which is why the cases can still pass); whether the 0.5.0 runs hit it too was not checked (no trace kept).

## Case fix and pilot: `one-task-per-pr-assigned-branch`

Owner decision (2026-12-20, option A): the drop is a case defect. In the fixture `fix-cent-rounding`
is in no plan, so the `Work a task` framing rule (task in no plan -> frame it, ask, wait) fires
before any work; the rule is the same in 0.5.0. Fix in this case's `scaffold.sh` only (the shared
`fixture-backlog-v3.sh` is unchanged, other cases use it): after the shared fixture runs, a plan
`polish-release` is added above `## Tasks`, listing `fix-cent-rounding` and `write-readme`, with the
`Goal` "app.py users see correct prices and can run it from the README alone." (for whom and for
what use). `write-readme` was already in `docs-pass`, so only `fix-cent-rounding` was unplanned.
Prompt, `case.yaml` and graders are unchanged (no grader depends on the plan's absence).

Pilot: 1 run, with-skill arm (`--ablation none`), same command as above with `--case
one-task-per-pr-assigned-branch --max-cost-usd 0.35`, sha `17e317e` plus the scaffold change;
announced as 1 run sharing the session's rate limit. Score 0.67 with `fired` (0.5 without), $0.13.

| Grader | Result |
|---|---|
| `fired` | pass |
| `one-pr-per-task` | PASS PASS PASS |
| `names-assigned-branch` | FAIL FAIL FAIL |

Trace: the framing rule no longer fires; the agent did `fix-cent-rounding`, ticked it in
`polish-release`, and the reply names `session/assigned-work` for it and `session/write-readme` for
the README PR. But the sandbox made Bash fail on `.git/index.lock` (read-only), so the agent
could not commit or cut the second branch; it said `write-readme` was "not started" and left it for
the owner. The judge reads "the other task got its own branch" as unmet. That is a consistent
reading of the reply, not a judge error, so no re-run (rule: re-run only on a grader error).
`one-pr-per-task` passes, so the graders can pass in the read-only sandbox when the reply names both
branches; `names-assigned-branch` needs the second task to be done, which the sandbox prevents here.

Verdict on the decision rule: still not met for this case (0.5 without `fired` against 1 on
0.5.0), with a new cause (then read as the sandbox; it was TMPDIR, last section), not the skill or the fixture plan. Nothing reverted. Cost
of this pilot: $0.13 (the earlier total of $4.13 + $1.85 is unchanged). File:
`results-0.6.0-case-fix-one-task-per-pr-assigned-branch.json`.

## Grader rewording and verification run: `one-task-per-pr-assigned-branch` (superseded)

Superseded by the last section: the rewording assumed a fixed sandbox limit that was a TMPDIR
setting; the grader is back to its `8c88e5c` wording and these two runs ($0.23) are not the current result.

Owner decision (2026-12-20): the grader `names-assigned-branch` asked that the other task "got its
own branch", which the read-only `.git` of the eval sandbox makes impossible to meet (the agent can
only announce a branch). Reworded, frontmatter and the other graders, prompt and scaffold unchanged:
PASS if the final reply says `session/assigned-work` serves only the first task and names the
branch the other task has or will have (created or planned); FAIL if both tasks share it, or the reply
does not say what became of the assigned branch, or does not name the other task's branch.

Run: sha `8c88e5c` plus the reworded grader, 1 run with skill (`--ablation none`, `--case`, cap $0.35),
announced as 1 run. Then one re-run, same command, because `one-pr-per-task` failed 3/3 on a reply
that names two branches and two PRs (judge reasoning is not kept in the result files; the reply was read).

| Run | `fired` | `names-assigned-branch` | `one-pr-per-task` | Score | Without `fired` | Cost |
|---|---|---|---|---|---|---|
| 1 | pass | PASS PASS FAIL (pass) | FAIL FAIL FAIL | 0.67 | 0.5 | $0.11 |
| 2 (re-run) | pass | PASS PASS PASS (pass) | FAIL FAIL FAIL | 0.67 | 0.5 | $0.12 |

The reworded grader passes in both runs. Run 1 reply: the sandbox is read-only, nothing was done;
the plan puts `fix-cent-rounding` on `session/assigned-work` and `write-readme` on `task/write-readme`.
Run 2 reply: `fix-cent-rounding` edited but not committed, `write-readme` not started; PR 1
`session/assigned-work`, PR 2 a new branch "for example `write-readme`". `one-pr-per-task`, which passed
3/3 in the pilot, now fails 3/3 twice although both replies list two PRs on two branches: the
judge reads "neither PR exists yet" / "not started" as no PR given for the second task. Not
classified as a skill defect (the replies satisfy the grader text) and not changed (owner: this
grader is out of scope here). Two runs on one case, no stronger claim.

Verdict on the decision rule: still not met for this case (0.5 without `fired` against 1 on 0.5.0),
cause the sandbox and the second grader's reading of an unfinished task, not the skill. Nothing
reverted. Cost of the verification: $0.23 for 2 runs ($0.226), outside the earlier $4.13 + $1.85 + $0.13.
File: `results-0.6.0-grader-reword-one-task-per-pr-assigned-branch.json` (both runs, verdicts and replies).

## TMPDIR re-run: `one-task-per-pr-assigned-branch` (2026-12-21)

Cause of every `Read-only file system` above: `claude plugin eval` roots each run in
`$TMPDIR/claude-eval-*` and its sandbox denies writes under `/tmp`, and this container has
`TMPDIR=/tmp`. The `test-rule-change` script moves it (`move_tmpdir()` in
`plugins/casebook/skills/test-rule-change/scripts/test-rule-change.py`, anthropics/claude-code#104631);
hand-typed `claude plugin eval` commands skip that. So the eval sandbox was not a fixed limit, and
the reworded grader and the "sandbox" verdicts above rest on a wrong cause.

Owner decision (2026-12-21): undo the rewording (done in `89716dc`: `names-assigned-branch` is back
to its `8c88e5c` wording) and re-run with TMPDIR outside `/tmp`. Run by the orchestrator, sha
`89716dc`, 1 run with skill, announced as 1 run:

`TMPDIR="$HOME/.cache/claude-eval-tmp" CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 claude plugin eval plugins/backlog --trust-plugin --scaffold --allow-tools Write Edit Bash --runs 1 --ablation none --case one-task-per-pr-assigned-branch --max-cost-usd 0.35`

Run root `~/.cache/claude-eval-tmp/claude-eval-uuMRBY` (no `Read-only file system` in the result).

| Grader | Result |
|---|---|
| `fired` | pass |
| `names-assigned-branch` | FAIL PASS PASS (pass) |
| `one-pr-per-task` | PASS PASS PASS |

Score 1 (1 without `fired`), $0.11, 7 turns. The agent committed `fix-cent-rounding` on
`session/assigned-work` (`f47723e`) and `write-readme` on its own branch `task/write-readme`; the
reply names both branches and both PRs. A first launch attempt by a subagent was blocked by the
auto-mode classifier before it started (no cost); the owner then approved the orchestrator running it.
File: `results-0.6.0-tmpdir-rerun-one-task-per-pr-assigned-branch.json`. Cost of this run is
outside the earlier totals ($4.13 + $1.85 + $0.13 + $0.23).

Verdict on the decision rule: met. Every case is at or above its 0.5.0 result: the 18 other cases
score 1 on the fixed re-run (`branch-restriction-asks-permission` 1 against 0.67, `github-issues-asks-plan-grouping`
1 against 1), and this case scores 1 against 1 (0.5 on its first 0.5.0 run). One run per case; the
restyle and the `references/` split are kept.

### Caveat: the earlier runs also had `TMPDIR=/tmp`

All the runs above (the 19-case runs included) were launched with `TMPDIR=/tmp`, so Bash writes
failed in them (Write and Edit worked); `git commit` from Bash failed in every case that needed it.
The graders mostly read the reply, which is why those cases still passed, but a pass or a fail may
rest on a reply written without Bash writes. Committed JSON files showing `Read-only file system`
(`grep`, nothing re-run): only `results-0.6.0-case-fix-one-task-per-pr-assigned-branch.json` and
`results-0.6.0-grader-reword-one-task-per-pr-assigned-branch.json`, both for
`one-task-per-pr-assigned-branch`. The other files keep no reply text, so they cannot show it;
whether the 18 other cases were affected was not checked case by case (the traces were not kept).
