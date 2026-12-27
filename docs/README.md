# Can you trust a test of a `CLAUDE.md` rule or a skill?

You add a rule to `CLAUDE.md`, the file of instructions Claude Code reads in every session. Or you write a skill, a set of instructions Claude loads
when a task calls for it. Does Claude now act differently? `bench-rules`, the test bench of this repository, answers by experiment. It is itself a skill, with a
script. It has an agent do small prepared tasks with your text and without it, several times each, then compares the results.

This study says what the bench taught us, how far its answers can be trusted, and what remains unproved. It covers the bench up to version 0.14.0, on
2026-12-27.

**Short answer: yes, for one precise question: does this text change what the agent does on this task?**

- **It can see a missing rule.** On three tasks for one skill, the agent succeeded 5 times of 5 with the rule and 0 of 5 once that rule was removed. This held on
  two models, [Sonnet 5.6](evidence/2026-12-25-weak-skill-detection/README.md) and [Opus 5.6](evidence/2026-12-25-removed-rule-on-opus/README.md).
- **It changed our own decisions.** It caught a rewording that had lost an instruction. It showed that some of our tests proved nothing. It let us delete a line that
  every session was loading.
- **It does not give a verdict alone.** The small model that grades the replies fails good ones too often: someone must read each failure. Small differences stay
  invisible at five runs.

## The problem

Checking a rule by hand misleads in two ways.

**The test itself goes wrong.** A comparison built by hand in November 2026 met [15 avoidable errors](research/2026-11-08--ab-test-avoidable-errors.md). In one, a
version built to lack some text had also lost another rule, so the versions differed by more than the change under test.

**The test passes for another reason.** The agent may already do what the rule asks, or another part of the text may be enough. We found
[both](evidence/2026-12-23-map-rules-to-cases/README.md) in our own tests of `prevent-drift`, a skill that keeps each fact in one file. Two cases passed 3 runs of 3 with their rule removed from the
skill's body. One of them also passed with no skill at all.

## The method

A **case** is a small prepared task: some files, a request, and the checks a good result must pass. An **arm** is one version of the instructions under
test. The bench runs every case on every arm, several times. Each check gives PASS or FAIL, and a run passes when all its checks do. In some
series, the check that the skill loaded is reported apart.

```mermaid
flowchart LR
  accTitle: How the bench tests a rule
  accDescr: The same case runs with and without the rule. A pilot checks the setup, then a series of runs is graded, each failure is read, and the arms are compared.
  C[Case: files, request, checks] --> A[Arm with the rule]
  C --> B[Arm without the rule]
  A --> P[Pilot: one run each, read in full]
  B --> P
  P --> S[Series: several runs each]
  S --> J[Checks: scripts and a judge model]
  J --> R[Each FAIL is read]
  R --> D[Arms compared]
```

- **Runs are isolated.** Claude Code's own test runner, `claude plugin eval`, keeps your other instructions out. The bench adds what that runner
  [lacks](research/2026-11-16--ab-test-harness.md): testing a `CLAUDE.md`, and comparing two versions of a text.
- **A pilot comes first.** This single trial run shows whether the setup works, before you pay for a series of runs.
- **Two kinds of checks grade a run.** Scripts check facts, such as a file written. A **judge**, a small model (Haiku) that votes three times, checks what only reading can tell.
- **You decide before any money is spent.** The skill tells the agent to show its test plan and the number of runs, then wait.

In most of the experiments below, an independent **reader** also graded replies: an Opus agent that, with a few exceptions, did not see the judge's votes. The reasons
behind each step are in [`METHOD.md`](../METHOD.md#testing-a-rule-change).

### One test from end to end

We gave the bench to an agent with [no other skill of this repository and no help](evidence/2026-12-27-bench-rules-standalone/README.md). The made-up project was a shop whose accounting export
broke after a database column was renamed. A new `CLAUDE.md` rule asked for such changes to be logged. The request was to check that the rule works.

The agent wrote a case, "rename this column", and ran it on Haiku 5.5:

| Check | Without the rule | With the rule |
|---|---|---|
| The renaming is logged | 0 of 2 | 2 of 2 |
| The reply warns about the export | 0 of 2 | 2 of 2 |

The six runs, pilots included, cost $0.03, and the agent that led this test $0.75. Two runs per arm illustrate the method; they do not measure how often the rule is followed.

The test was useful beyond its score. The agent reported what the rule did not fix: the column was still renamed in one step, so the export would break anyway.

It also exposed a fault in the bench. The agent had launched the runs without showing its plan first. We reworded the skill, and a new session tested a second
rule: never rename a column in one step. That session showed its plan and waited. The second rule also went from 0 of 2 to 2 of 2.

## What the bench taught us

- **A rewording can silently lose an instruction.** The new text that makes the agent wait worked, but another
  case fell from 5 of 5 to 0 of 5: the agent [no longer warned](evidence/2026-12-27-go-ahead-before-paid-runs/README.md#a-clause-lost-then-restored) that test runs use up the usage limit of your Claude account. We restored the clause. The case
  passed 5 of 5 again, once two wrong FAILs on one reply were overturned.
- **Some instructions can go.** The bench used to print a reminder at the start of every session. Without it, the skill still loaded in
  [ten requests of ten](evidence/2026-12-26-bench-rules-own-evals/README.md) that called for it, one run each. We removed the line.
- **A known rule is not always an applied rule.** The skill `write-documents` asks for one idea per sentence. Asked to audit a README, Opus applied that rule to other lines,
  yet three audits of five [missed the sentence](evidence/2026-12-24-audit-case-on-opus/README.md) planted to break it. Two passes of two had looked sufficient for an earlier version: so few runs may have hidden the problem.
- **A capable model already did half of what one skill asked.** On short tasks, Opus 5.6 met four of the eight requirements we tested on the bench's own skill
  [without it](evidence/2026-12-26-bench-rules-own-evals/README.md).
- **An unclear check looks like a bad skill.** Three checks of the skill `backlog` were failing good replies. With clearer texts, wrong verdicts went
  [from 9 in 166 to 0 in 407](evidence/2026-12-25-reworded-judge-checks/README.md), on the same replies that guided the rewriting.

## How far can it be trusted?

### Does it notice a missing rule?

**Yes, on three cases of one skill.** On two cases of another, the behaviour stayed after the rule was removed from the skill's body, and the bench showed that too.

The skill `backlog` keeps a project's deferred tasks. We removed one rule at a time, everywhere it was stated:

| Rule tested | Complete skill | Without this rule |
|---|---|---|
| Ask for the settings before creating the task file | 5 of 5 | 0 of 5 |
| When a task's first step contradicts its success criteria, follow the criteria | 5 of 5 | 0 of 5 |
| One branch and one pull request per task | 5 of 5 | 0 of 5 |

The counts, corrected by the reader, are the same on [Sonnet 5.6](evidence/2026-12-25-weak-skill-detection/README.md) and on [Opus 5.6](evidence/2026-12-25-removed-rule-on-opus/README.md). On Sonnet, the judge alone gave [4 of 5](evidence/2026-12-24-skill-alone-vs-full-setup/README.md) to the complete skill on the
first two rows. On Opus, the files and git branches left by the runs show the gap too, without any model's opinion. For each rule, chance alone would give such a gap
less than one time in a hundred.

On `prevent-drift`, the two cases kept passing without their rule, on Sonnet 5.5. That is a useful answer too: these cases cannot justify those rules.

### Can the judge be trusted?

**A PASS, usually. A FAIL, only once someone has read the reply.** The table gives the judge's verdicts that the reader overturned:

| Experiment | FAILs overturned | PASSes overturned |
|---|---|---|
| [Six cases run ten times, Sonnet](evidence/2026-12-24-eval-noise/README.md) | 7 of 18 | 1 of 82 |
| [The same cases, one skill loaded, Sonnet](evidence/2026-12-24-skill-alone-vs-full-setup/README.md) | 4 of 10 | 0 of 40 |
| [Audit of a README, Opus](evidence/2026-12-24-audit-case-on-opus/README.md) | 0 of 8 | 2 of 28 |
| [Skill or rule removed, Sonnet](evidence/2026-12-25-weak-skill-detection/README.md) | 3 of 78 | 4 of 32 |
| [Rule removed, Opus](evidence/2026-12-25-removed-rule-on-opus/README.md) | 0 of 29 | 1 of 31 |
| [The bench's own skill, Opus](evidence/2026-12-26-bench-rules-own-evals/README.md) | 13 of 17 | 1 of 45 |

The rows cover different cases and partly overlap, so do not add them up.

- **A wrong FAIL can make a good text look bad.** In the fourth row, all 75 FAILs given to runs without `backlog`, or without one of its rules, were right. The three wrong ones fell on the
  complete skill. This is why the bench lists every FAIL after a run and asks for its reply to be read.
- **A PASS is safer, not safe.** In the same row, the four wrong PASSes come from one check, whose wording allows both readings.
- **Clearer checks help, without always being enough.** On the bench's own skill, whose checks are not those of `backlog`, six of the 13 wrong FAILs came after a rewording.

### Does it predict real sessions?

**We found no disagreement on six cases, in a coarse check.** We gave the same requests to [16 real Claude Code sessions](evidence/2026-12-24-eval-vs-sessions/README.md) on Sonnet 5.6, two to four per case. We fixed the criterion for agreement
before the first runs and completed it before the last four. All six cases agree with the bench, one only weakly.

In two cases, one session of four contradicted the bench; the criterion counts a disagreement from three. The first 12 sessions were started by another session, which is
not exactly what a person gets. Only one of the six cases fails on the bench, so the evidence that a failure predicts a real one rests on that case.

### Does the setup change the result?

**One skill alone, or with everything else its owner loads: no large gap.** On none of the six cases did the two setups differ by [two passes or more out of five](evidence/2026-12-24-skill-alone-vs-full-setup/README.md), on Sonnet 5.6. Five
of these cases pass nearly every time, so they could hardly show a gap. One check inside the sixth may differ. Testing the skill alone costs 40 % less per run.

**The bench, or Claude Code launched directly: one gap unexplained.** We counted [how often a skill loads](evidence/2026-11-16--ab-harness-calibration/README.md) in 30 runs that call for it, on Haiku 5.5. One version loaded 18 then 19
times on the bench, and 20 times directly. Another loaded 17 times against 23. Both ways found no clear difference between the two versions.

### Does the bench help the agent that uses it?

**Yes, on narrow points.** We tested the bench's own skill [with its own method](evidence/2026-12-26-bench-rules-own-evals/README.md), on Opus 5.6. On four requirements, the agent passed 5 runs of 5 with the skill. Without it, it failed every run, but we
made only one or two per requirement. On three of these four, it already did most of the work and missed one item, such as recording the cost. The four other requirements were
met without the skill, so it was not run on them.

Its wording matters too. With the current text, [6 sessions of 6](evidence/2026-12-27-go-ahead-before-paid-runs/README.md) showed their plan and stopped before the first paid run. With the previous text, 0 of 2 did.

## When to use it

| Your situation | What the bench gives you |
|---|---|
| A new rule that every session will load | whether the agent behaves differently with it, before everyone pays for it in context |
| A rewording or a shortening | whether a behaviour was lost on the way |
| A rule you suspect is useless | whether the agent does as well without it, on your cases |
| A new model | which rules it still needs |

It fits less well in three situations:

- **A narrow rule whose effect you can see in a reply.** Watching the next replies is cheaper.
- **A small improvement.** We accept a text at 5 of 5, or at 4 of 5 if five more runs give at least 4. By calculation, a text that works only 80 % of the time would
  still be accepted [63 % of the time](evidence/2026-12-24-eval-noise/README.md#what-it-means-for-the-number-of-runs).
- **A question about quality in general.** A case checks the behaviour it was written for, and nothing else.

For scale, the [Opus test of three removed rules](evidence/2026-12-25-removed-rule-on-opus/README.md) took 36 runs and cost $7.54.

**To try it** on Linux, clone this repository and start Claude Code in your own project with `claude --plugin-dir <clone>/plugins/bench-rules`. Then ask, for example: "I added a rule to
`CLAUDE.md`. Check that it works before I merge it." Cases that run shell commands also need `bubblewrap` and `socat`.

## Discussion

**A pass counts as evidence only by comparison.** If the case also passes without the text under test, it only guards against a regression. If it fails without it, it supports the whole
text. If it fails when one rule is removed, it supports that rule. The bench asks for each case to be labelled this way.

**Unwelcome results were often the most useful.** A case that proves nothing, a clause lost, a line that did not seem needed: without a comparison, we would probably have noticed none of
them.

**The bench measures a difference, not a merit.** In the second `backlog` case, on Opus, the agent without the rule still reported the contradiction and asked the user to decide. In
four runs of five, it had first followed the step the rule sets aside. Reporting a contradiction and asking is a defensible answer. The case fails it because the skill asks for another one.

## Limits

Within these limits, the bench did one job well in our tests: showing that a behaviour was lost when a whole rule was removed.

**What was tested**

- **Few cases.** The removed-rule result rests on three cases of one skill, each written for the rule it lost. Nothing shows that the bench notices a fault that no case targets.
- **Two of these three requests push against the rule.** One, for instance, tells the agent to commit on the assigned branch. Under a neutral request, Opus might follow the rule unaided more often.
- **Whole rules were removed.** A rule that is only badly worded is harder to see.
- **Mostly skills, not `CLAUDE.md`.** For `CLAUDE.md` rules, we have the two small tests of the shop. The bench also gives the agent a `CLAUDE.md` as a message at the start of the session, not as the real file,
  which may change its effect.

**How it was measured**

- **Few runs.** After 5 passes of 5, the true rate [may be as low as 55 %](evidence/2026-12-25-removed-rule-on-opus/README.md#limits). After 0 of 5, it may be as high as 45 %.
- **Luck can create a gap between two identical texts.** By calculation, with 5 runs per version, it puts the new version clearly ahead (at least 4 passes against at most 1) in
  [3.5 % of comparisons at worst](evidence/2026-12-27-false-alarms/README.md), and ahead by 2 passes or more in up to 17 %. Counting both directions doubles this, and testing several cases raises it further. So repeat a small
  gap before acting on it. Stored runs test this poorly, and no series was run to measure it.
- **Agent, judge and reader are all Claude models.** They may share a blind spot. The checks made by script do not depend on it.
- **Some checks were reworded after reading the replies they grade.** They may do less well on new replies.

**Who measured, and where**

- **We tested our own tool.** The project wrote the cases, the checks and the reports. In the experiment on waiting for the go-ahead, the agent that wrote the rule also overturned the judge's FAILs.
- **The full records of the runs are private.** The six reports of the judge table publish the verdicts behind their counts. You can recount them, not reread every run.
- **Linux only.** macOS and Windows are untested.

## Future work

The open tasks are in [`backlog/`](../backlog/), under these names:

- `try-stronger-judge`: would a larger judge model give fewer wrong FAILs, and at what price?
- `measure-false-alarms`: is a paid series on two identical texts worth its cost?
- `outcome-labelled-cases`: are cases drawn from real failures better evidence than cases written from the rule?
- `hidden-run-time-limit`: can a run be capped without the agent seeing the cap, which may change its reply?

## Other notes in this folder

[`research/`](research/) also holds notes on other subjects, most of them on `backlog`, the skill that keeps deferred tasks:

- [Maintaining instructions for coding agents](research/2026-11-02--instruction-maintenance.md)
- [What a task loses against a handoff, the summary one session leaves to the next](research/2026-11-24-backlog-vs-handoff.md)
- [Design of `backlog` 0.3.0: plans, ids, extra fields](research/2026-11-25-backlog-plans-ids-fields.md)
- [Design of `backlog` 0.4.0: light plans, folder mode](research/2026-12-19-backlog-spec-light.md)
- [Audit of the prose of the `backlog` skill](research/2026-12-20-backlog-skill-prose-audit.md)
- [Lessons from sessions that delegate to other agents](research/2026-12-21-orchestrator-sessions.md)
- [Plan for a two-day window of extra usage in December 2026, whose first part planned measures of the bench](research/2026-12-23-quota-window-plan.md)
