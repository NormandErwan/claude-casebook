# Plan for the extra usage window of 2026-12-23 to 2026-12-24

The owner can reset the weekly usage gauge once before its usual reset on Thursday evening. **Use the
window to make eval results trustworthy first (lot 1), then to test the skills that serve all the
others (lot 2), then the riskiest ones (lot 3).** An eval runs a skill on a test case, then a judge
model or a script grades the reply. Each pass or fail check is a grader. A pilot is one trial run before a
series.

This plan covers both repositories, this one and NormandErwan/Claude. It covers no release, README or
installer work.

## Constraints

- The reset clears the five-hour and weekly usage. It expires on December 24 at 11:59 pm PT, and the
  usual weekly reset does not move ([Anthropic help page](https://support.claude.com/en/articles/19096155-holiday-2026-usage-promotion), read 2026-12-23).
- Usage counts half until January 3, 4 pm PT (same page). Work left after Thursday still runs at half rate.
- The five-hour limit still applies, except on verified Ultra accounts. It may cap the window before the
  weekly limit does.
- Use the reset when a limit blocks work, and before the usual weekly reset on Thursday evening.

## Lots

Costs are API-price equivalents, not a bill. They are extrapolated from past runs: about $0.09 per
Sonnet run with the skill (19 runs of `backlog` 0.6.0) and $0.27 per Opus run (46 runs of
`write-documents` 1.2.0). Both come from 5.5 models with one skill loaded. The owner's full setup is larger, so
it will cost more; the first pilots reset these figures. They leave out the sessions that write the cases and read the results, whose
share of the weekly gauge is not known yet.

| Lot | Content | Runs | Cost |
|---|---|---|---|
| 1. Bench | judge errors, noise, match with real sessions | ~80 | ~$10 |
| 2. Method | `test-rule-change` and `log-rule-incident`, then `write-skill` | ~200 | $15-50 |
| 3. Skills at risk | `verify-sources`, then `prevent-drift` | ~200 | $15-50 |
| 4. If usage remains | `find-cause`, `write-french`, `handoff`, `write-hook` | ~300 | $25-80 |

Why this order:

- **Lot 1:** a passing case does not yet prove much. Both `prevent-drift` cases still passed 3 of 3 with
  their rule removed ([exploration](../evidence/2026-12-23-map-rules-to-cases/README.md)).
- **Lot 2:** these skills write and test all the others.
- **Lot 3:** `verify-sources` is named in 20 `fact-corrected` or `skill-gap` rows of the
  NormandErwan/Claude `RETROSPECTIVE.md`. A row that names a skill is not always a failure of that skill.
  `prevent-drift` was called in 1 of 6 runs.

This puts rule testing ahead of shipping, for this window only. It departs from the order of
`BACKLOG.md` `Objectives` (owner, 2026-12-21).

**What waits for lot 1:** only the scored runs of lots 2 to 4, trigger tests included. Unscored work starts at once, in parallel:

- `casebook-spec`: the requirements of `test-rule-change` and `log-rule-incident`.
- `write-skill`: the list of its rules, each with its case or `uncovered`.
- `verify-sources`: repair the existing cases of
  [`verify-sources-not-firing`](https://github.com/NormandErwan/Claude/blob/main/backlog/tasks/verify-sources-not-firing.md),
  which was waiting for budget. The check of its case `S2` is too lax, and its case `S5` is distorted by its
  own setup. That task is also blocked by `plugin-eval-fidelity-gap` in the same repository, so the repair
  first needs its own task there.

## Choices approved by the owner (2026-12-23)

- **Coverage:** one case per requirement, failing without the skill, plus 15 to 20 cases that check when
  the skill loads. A requirement with no case is declared. Rerunning a case with its rule removed is kept
  for rules whose value is in doubt.
- **Bench:** extend `test-rule-change.py`, which drives `claude plugin eval`. No new bench.
- **Models:** Sonnet 5.6 to explore, Opus 5.6 for the runs that decide a release.
- **Guards first.** The guards against launch mistakes come before any paid run (`guard-eval-runs`). The
  check of compared graders and the hook against hand-typed runs do not hold the runs back
  (`guard-eval-compare-hook`).
- **What is kept.** Compact results and one passing and one failing reply per grader stay in this
  repository. Full traces go to [claude-traces](https://github.com/NormandErwan/claude-traces), which the
  owner opened for them and made private (`store-eval-traces`).

## Changes to lot 1, proposed and not yet confirmed by the owner

- **Two setups instead of one.** Publication evals load the skill alone, while the lot below runs only the
  owner's full setup, so it would not validate the evals of lots 2 to 4. Running both takes about 140 runs
  and $15 instead of 80 runs and $10, with a stop at $20 instead of $15. A case differs between setups when
  its passes differ by 5 or more out of 10. Two such cases -> ask the owner which setup lots 2 to 4 use.

## Tasks of each lot

| Lot | Tasks |
|---|---|
| 1 | the plan [`trusted-eval-bench`](https://github.com/NormandErwan/claude-casebook/blob/fcceae58a19057719a9329045f420a649a3ce08b/backlog/plans/trusted-eval-bench.md) |
| 2 | `casebook-spec`, `run-casebook-evals`; `list-write-skill-rules`, `run-write-skill-evals` |
| 3 | [`verify-sources-not-firing`](https://github.com/NormandErwan/Claude/blob/main/backlog/tasks/verify-sources-not-firing.md); `strengthen-prevent-drift-trigger`, `run-prevent-drift-evals` |
| 4 | `run-find-cause-evals`, `run-write-hook-evals`. `write-french` and `handoff` live in NormandErwan/Claude and have no task yet |

## Lot 1 in detail

The goal is to know whether an eval result can be trusted to publish or change a skill. The lot tests the
bench, not the skills: is the judge right, does a case give the same result twice, does the bench predict
real sessions?

The tasks are in the plan [`trusted-eval-bench`](https://github.com/NormandErwan/claude-casebook/blob/fcceae58a19057719a9329045f420a649a3ce08b/backlog/plans/trusted-eval-bench.md). They
share six cases, so one series of runs serves the judge check, the noise measure and the comparison.

| Case | Why it is in the set |
|---|---|
| `prevent-drift` `restate-config` | The skill rarely loads by itself |
| `backlog` `first-use-asks-conventions` | Changed result between two runs of one version, on one judge vote |
| `backlog` `one-task-per-pr-assigned-branch` | Needs Bash and commits, which past runs blocked |
| `backlog` `next-vs-done-when-conflict` | Passed with the skill, failed without |
| `backlog` `control-no-backlog` | The skill must not load |
| `write-documents` `t13-audit-doc` | One of its graders passed 3 of 4 runs |

These reasons come from runs on 5.5 models. No 5.6 run is recorded in either repository.

Runs use Sonnet 5.6 and load what the owner's sessions load: his `CLAUDE.md` and the 29 installed skills.
A case passes when all its graders pass, except the one that checks whether the skill loaded. That one is
reported apart, with two exceptions. In `control-no-backlog`, a skill that loads fails the case. In
`restate-config`, how often the skill loads is a result of its own.

1. **Keep the traces** (`pilot-trace-no-cost-cap`, no run), **then block the launch mistakes**
   (`guard-eval-runs`, no run), **then store the traces for good** (`store-eval-traces`, 1 trial run). The script deletes the transcript of every
   run, scored runs included, so a failure cannot be read afterwards.
2. **Collect the replies** (`measure-eval-noise`, 6 trial runs, then 6 cases x 10 runs).
3. **Check the automatic judge** (`check-eval-judges`, no run). An Opus agent that does not see the
   judge's votes labels the 60 replies, and the file each judge read when it graded a file. A grader wrong on 2 replies of 10 or more is reworded, and the
   same replies are judged again. `claude plugin eval` documents no way to judge a stored reply, so how to
   do it is settled in the task.
4. **Read the noise** (`measure-eval-noise`). The owner picks the publication rule from the table below,
   knowing where the measured cases fall.
5. **Compare with real sessions** (`compare-eval-real-sessions`, 6 cases x 2 sessions). A case disagrees
   when both sessions contradict at least 9 of its 10 runs. One session of two contradicting -> 2 more
   sessions. Two cases that disagree -> stop and ask the owner.

The lot stops at $15, real sessions included, and at the first quota error.

Chance that a case is accepted, by its true pass rate (computed, binomial):

| Publication rule | 50 % | 70 % | 80 % | 90 % | 95 % |
|---|---|---|---|---|---|
| Today: 2 of 2, or 1 of 2 then 2 more passes | 38 % | 70 % | 84 % | 96 % | 99 % |
| 5 of 5 | 3 % | 17 % | 33 % | 59 % | 77 % |
| 8 of 10 | 5 % | 38 % | 68 % | 93 % | 99 % |

**What lot 1 will not prove**

- Ten runs leave a wide margin: a case that passes 10 of 10 may still fail one time in four (computed: a case
  with a true rate of 75 % does it 6 % of the time).
- The noise is measured on Sonnet, while Opus runs decide a release.
- Six chosen cases show examples, not the rate of all cases.
- The comparison is a smoke check. A case that always passes in the bench and half the time in real
  sessions would fail both sessions only one time in four.

## Owner's part

| When | Decision or action | Without an answer |
|---|---|---|
| Before lot 1 | Approve the paid runs and the 12 real sessions; give both gauges | Nothing paid starts |
| A limit blocks work, before Thursday's usual reset | Use the reset in Settings > Usage. With usage credits on, it may not be offered at the limit (same help page) | Sessions wait |
| After lot 1 | Publication rule, bench kept or not; give the weekly gauge | Lots 2 and 3 go on with unscored work |
| During lot 2 | Review the requirement lists | No scored run on that skill |
| End of the window | Read the results of lots 2 and 3 | Nothing is merged or published |

The gauge before and after lot 1 gives the cost of a lot as a share of the week. The size of lots 2 to 4
is set again from it.

## Critical analysis

An agent that had not seen the reasoning attacked the first draft. Its valid points are fixed above.
These weaknesses remain:

1. **Exhaustive testing will probably not fit in the window.** Only `backlog` has a written list of
   requirements. Every other skill needs one, reviewed by the owner, before its cases mean anything. A
   realistic target for Thursday is lot 1 closed, `test-rule-change` or `write-skill` scored, and the cases
   of `verify-sources` ready.
2. **The owner's time runs out before the tokens.** The plan asks for four answers in about 24 hours.
3. **The amount to spend is unknown.** The table adds up to $65-190, and nobody has measured what a week
   allows. The plan may exceed the window or leave most of it unused.
4. **Nothing forces the haste.** Usage counts half until January 3. Only what remains unused on Thursday
   is lost, so a rushed scored run is worse than one made the week after.
5. **One model family writes the skill, its cases, its graders and the check of the judge.** A shared blind
   spot stays invisible. Two counterweights: cases drawn from real incidents (`outcome-labelled-cases`),
   and the owner reading a sample of the disagreements.
6. **`test-rule-change` is tested with its own method.** A flaw in the method can hide itself. Real
   sessions are the only outside check here.
7. **Older results lose value.** They come from 5.5 models. A published skill may need new scores on 5.6,
   which this plan does not count.

The review of the two bench tasks (2026-12-23) added four weaknesses. Each one changes a task:

| Weakness | Consequence | Change |
|---|---|---|
| The script's free tests replace `claude` with a stand-in | They cannot show that a real run leaves the right files | `store-eval-traces` opens with one real pilot, about $0.10, once the owner approves it |
| `run` must count the cases itself, because a load at $0 lists none | A Claude Code update can make the count wrong | `guard-eval-runs`: `run` also compares its count with the runs in the result, and reports a gap |
| The pilot receipt shows that the pilot ran, not that someone read it | A leak from the setup can still reach the full run | `guard-eval-runs`: the receipt holds the pilot's trace path, and `run` prints it before launching |
| A hook in this repository's settings acts only in sessions opened here, and misses `bash -c` and scripts | A paid run typed by hand in NormandErwan/Claude is not blocked | `guard-eval-compare-hook`: ship the hook in a plugin of its own with the bench (`extract-eval-bench-plugin`), and add it to NormandErwan/Claude, which installs skills without the plugin |
