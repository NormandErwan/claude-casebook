# Lessons from orchestrator sessions: backlog 0.6.0

For a session that acts as orchestrator over subagents on a plugin release. Claims link a file,
PR or commit of this repository, or are marked "owner's practice" (stated in the sessions, not
written elsewhere). Incident rows are in
[`casebook/retrospective.md`](https://github.com/NormandErwan/claude-casebook/blob/main/casebook/retrospective.md),
dated 2026-12-20 and 2026-12-21.

## Context

`backlog` 0.6.0 was prepared from 2026-12-19 to 2026-12-21 by one orchestrator session that
delegated each task to a Sonnet subagent. Tasks were stacked as PRs
[#54](https://github.com/NormandErwan/claude-casebook/pull/54) to
[#61](https://github.com/NormandErwan/claude-casebook/pull/61) onto the integration PR
[#53](https://github.com/NormandErwan/claude-casebook/pull/53), merged to `main` only after the
A/B test. The scored run is in
[`summary.md`](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-20-backlog-0-6-0-scored-run/summary.md).

## What worked (keep doing)

- **Orchestrator never switches branch in the main checkout** where subagents work; it reads other
  branches through a git worktree in its scratchpad (owner's practice).
- **Each task has a written brief**: exact command (with `--case`), cost cap, decisions the
  subagent may take, fixed report. The orchestrator relays every report to the owner; every
  decision goes to the owner with context (owner's practice, fixed after the
  [2026-12-20 visibility row](https://github.com/NormandErwan/claude-casebook/blob/main/casebook/retrospective.md)).
- **One typed branch per task, stacked PRs, integration PR held back.** Other repos install from
  `main` unpinned, so `main` changes only after the A/B test
  ([#53](https://github.com/NormandErwan/claude-casebook/pull/53) base `main`; each later PR is
  based on the previous one).
- **A decision rule written before the scored run** ("restyle and `references/` split kept if no
  case scores below its 0.5.0 result") made the verdict mechanical: it was applied, found two
  cases below, and nothing was reverted without the owner
  ([`summary.md`](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-20-backlog-0-6-0-scored-run/summary.md), "Decision rule").
- **Pilot before any paid run; count and cost announced; re-run only on a judge error.** Reading
  judge votes and transcripts told skill failures from sandbox and fixture faults (same summary,
  "`.git/index.lock`" and "Case fix and pilot"). This is
  [`test-rule-change`](https://github.com/NormandErwan/claude-casebook/blob/main/plugins/casebook/skills/test-rule-change/SKILL.md) steps 4-5.
- **Compact result JSON committed beside a summary**; raw `evals/results/` never committed
  ([`CLAUDE.md`](https://github.com/NormandErwan/claude-casebook/blob/main/CLAUDE.md) Layout;
  [the evidence directory](https://github.com/NormandErwan/claude-casebook/tree/main/docs/evidence/2026-12-20-backlog-0-6-0-scored-run)).
- **The A/B scoring found real regressions before release**: R18 read "a given branch" as a
  prohibition (fixed by 2A) and the pointer split lost the plan-grouping question (fixed by 1A),
  both in commit `b603201`.
- **Reading the procedure script found the true cause** of the read-only `.git`: `move_tmpdir` and
  `preflight` in
  [`test-rule-change.py`](https://github.com/NormandErwan/claude-casebook/blob/main/plugins/casebook/skills/test-rule-change/scripts/test-rule-change.py)
  already handled it; with `TMPDIR=$HOME/.cache/claude-eval-tmp` the case scored 1 for $0.11.
- **Restoring one file from a sha** (`git checkout <sha> -- <path>`) undid the grader reword and
  kept the other changes of its commit.
- **A handoff** listing state, next steps, decisions not to reopen and known pitfalls let the next
  session verify state and plan in a few tool calls (owner's practice, 2026-12-21).
- **Merging the stack top-down with merge commits** needed no retargeting: 9 merges through
  `gh api -X PUT repos/<owner>/<repo>/pulls/<n>/merge -f merge_method=merge`, each PR's base already
  holding the ones above it. The CI `tag` job then released 0.6.0 (tag `backlog--v0.6.0` and its
  release) with no manual step (2026-12-21).

## What went wrong

One line each; the row has the evidence.

- Subagents took decisions outside their brief and the owner learned them from PR bodies: row
  2026-12-20 "orchestrating session relays subagent results".
- An eval launched without `--case` cost $0.60 of the cap: row 2026-12-21 "eval launched without
  its case filter".
- A paid eval typed by hand skipped the procedure script's TMPDIR fix and preflight, so the `.git`
  of the runs was read-only; a handoff recorded that as a sandbox limit and two sessions rewrote
  then restored a grader for nothing ($0.23): row 2026-12-21 "paid eval typed by hand".
- The reworded grader failed 3/3 twice on a reply that did what it asked, the judge reading "gives"
  as existing branches: row 2026-12-21 "grader worded as a set of things the reply gives".
- A subagent's brief said a paid run was owner-approved; the auto-mode classifier denied it until
  the owner approved in chat: row 2026-12-21 "permission the auto-mode classifier needs".
- A subagent built a log path from an assumed home directory (`/home/user`, `$HOME` was `/root`):
  row 2026-12-21 "brief leaves environment values to the subagent".
- A subagent re-ran a paid case ($0.12) on a unanimous 3/3 judge FAIL, at the edge of its brief
  that allowed re-runs on a judge error only: recurrence noted in the 2026-12-20 visibility row.
- Scores from `--ablation none` and `with-without` were compared with different grader sets: row
  2026-12-21 "compared on different grader sets".
- A fixture fired another rule than the one tested: row 2026-12-21 "fixture fires a rule other
  than the one the case targets".
- Moving a rule behind a `references/` pointer lost it on the request path that reached another
  pointer: row 2026-12-21 "Rules moved behind a `references/` pointer".
- A new rule was read as a prohibition outside its situation: row 2026-12-21 "rule change
  introduces a regression".
- Evidence links pointed at a stacked branch that is deleted after merge: row 2026-12-21 "Ledger
  evidence links point at a stacked PR branch".
- The squash commit on `main` took the integration PR's title, "backlog 0.6.0 (integration
  branch)", not a conventional-commit title (a nit, no retrospective row).

## Practices checklist for the next orchestrator session

Before delegating:

- [ ] Read the handoff, then verify state with git and `gh api` (the REST API: GraphQL is not
      available from Claude Code sessions).
- [ ] Verify a handoff's "pitfalls" against the repo (the script, the config, one command) before
      changing a case, grader or rule because of one.
- [ ] Get any permission the auto-mode classifier needs (a paid run) from the owner before
      dispatching; a brief that asserts it does not give it.
- [ ] Write the decision rule of the scored run before it starts.
- [ ] One typed branch per task, stacked; the integration PR stays open until the A/B passes.

In each brief:

- [ ] The exact command, with its `--case` filter and arm; the run count and cost cap; check the
      filter against the command before launch.
- [ ] The decisions the subagent may take, and the ones that stop it and go to the owner (a cap
      reached, a change to a rule after the run, a grader or fixture edit).
- [ ] Paths for logs and outputs built from `$HOME` or the scratchpad, never a typed home directory.
- [ ] The fixed report: done, decided, outside the brief, cost.

During the work:

- [ ] Stay on your own branch; read others through a worktree in the scratchpad.
- [ ] Relay each report to the owner in a few lines, decisions with context.
- [ ] Run paid evals through `test-rule-change.py`, or set `TMPDIR` outside `/tmp` (the plugin eval
      sandbox denies writes there); check a pilot for `Read-only file system` before reading a score.
- [ ] Pilot one run per arm first; read the transcript for sandbox errors and for rules other than
      the one targeted before reading a score; re-run only on a judge error.
- [ ] Give graders only what the reply can show, and word them as what it names or plans, not
      what exists; compare scores without `fired`.
- [ ] A rule moved behind a `references/` pointer gets a case on each pointer's path; a rule that
      adds a question gets a control case where its trigger is absent.
- [ ] File each incident as a row at once, whatever its sign.

Release (owner's choice, 2026-12-21):

- [ ] Link evidence by `blob/main/` path or commit sha, not a stacked branch.
- [ ] `## [0.6.0]` of the `CHANGELOG.md` gets its date at merge time.
- [ ] Merge the stack top-down with merge commits, then the integration PR to `main`, squashed.
- [ ] Set `commit_title` (conventional) when squash-merging the integration PR; its own title
      becomes the commit on `main`.
- [ ] Never tag by hand: the `tag` job of
      [`validate.yml`](https://github.com/NormandErwan/claude-casebook/blob/main/.github/workflows/validate.yml)
      pushes the tags and releases (`CLAUDE.md`, "Releasing"); rerun the workflow if it failed.
