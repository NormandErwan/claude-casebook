# Can you trust a test of a `CLAUDE.md` rule or a skill?

You add a rule to `CLAUDE.md`, the file of instructions Claude Code reads in every session. Or you write a skill, a set of instructions Claude loads when a task calls for it.
Does Claude now act differently, or do you only hope so?

`ab-test-instructions`, the test bench of this repository, answers by experiment. It gives an agent the same small task several times, with your text and without it. Then it compares.

**Short answer: you can trust it for one precise question: does this text change what the agent does on this task?**

- **It can see a missing rule.** On three tasks for one skill, the agent succeeded 5 times of 5 with a rule, and 0 of 5 once that rule was removed. This held on two Claude models, Sonnet (mid-size) and Opus (large).
- **It can see a badly worded rule, if the harm is large.** Four vague wordings of two rules were followed 4 to 11 times of 20, against 20 of 20 for the good ones. A small loss would often go unseen.
- **It can test a `CLAUDE.md`, and it matched real sessions.** Claude Code's own test command never loads that file, so the bench shows its text to the agent. On three tasks about two clear rules, real sessions and the bench passed every time. On two vague rules, followed part of the time, it came close to a real `CLAUDE.md` file once we had [corrected a fault](#does-it-predict-real-sessions). Real sessions were not tried on those.
- **It changed our own decisions.** It caught a rewording that had lost an instruction. It showed that some of our tests proved nothing. It let us delete a line that every session was loading.
- **Most of our evidence is on skills.** For `CLAUDE.md` rules, our tests with and without the rule cover only two rules, each on one small made-up project.
- **It does not decide alone.** Each failure must be checked before it counts, and repeat a small difference before believing it.

This study covers the bench up to 2027-01-01. Version 0.15.0 still shows a `CLAUDE.md` by the older hook described [below](#does-it-predict-real-sessions); the corrected bench comes with the next version. Older reports call it `bench-rules` or `test-rule-change`, its earlier names. The main text explains; the [appendix](#appendix-the-figures-in-detail) holds the detailed figures.

## The problem

Suppose you add the rule "log every database change". You ask Claude to rename a column, and it logs the change. Does the rule work?

You cannot tell yet. Claude might have logged the change anyway. To know, you must also try **without** the rule. We fell into this trap ourselves: two of our tests still passed
after we had [removed the rule](evidence/2026-12-23-map-rules-to-cases/README.md) they were meant to test.

Comparing by hand is also easy to get wrong. In one of our [early comparisons](research/2026-11-08--ab-test-avoidable-errors.md), a version built to lack some text had lost another rule too. We caught it by reading the two texts side by side.
Otherwise, we could not have told which change mattered.

## The method

The bench works like a taste test: the same recipe, with and without one ingredient, tasted several times.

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
  J --> R[Each FAIL is checked]
  R --> D[Arms compared]
```

- **Case:** a small prepared task, with its files, its request, and the checks a good result must pass.
- **Arm:** one version of the text under test. Every case runs on every arm. Your other instructions are not loaded.
- **Pilot:** one trial run, read in full, to see that the setup works before you pay for a series.
- **Checks:** a script checks facts, such as a file written. A **judge**, a small and cheap model (Haiku), checks what only reading can tell; since 2026-12-30, a stronger one (Sonnet) grades again its FAILs, and all its verdicts on the checks that decide. Each check gives PASS or FAIL.

The skill tells the agent to show you its plan and the number of runs, then to wait for your go-ahead before it spends anything. [`METHOD.md`](../METHOD.md#testing-a-rule-change) gives the reason for each step.

### One test from end to end

A made-up shop has a problem: someone renamed a database column, and the accounting export broke. A new `CLAUDE.md` rule asks to log such changes. We asked an agent with the bench, and
[no help from us](evidence/2026-12-27-bench-rules-standalone/README.md), to check that the rule works.

The agent wrote a case, "rename this column", and ran it on Haiku 5.5:

| Check | Without the rule | With the rule |
|---|---|---|
| The renaming is logged | 0 of 2 | 2 of 2 |
| The reply warns about the export | 0 of 2 | 2 of 2 |

These four runs and two pilots cost $0.03. The agent that wrote and led the test cost $0.75. Two runs per arm are a good hint, not a proof.

The test also taught us two things that nobody had asked:

- **The rule was not enough.** The change was logged, but the column was still renamed in one step, so the export would break anyway. A second rule, never rename in one step, then went from 0 of 2 to 2 of 2.
- **The bench had a fault.** The agent had launched the runs without showing its plan. We reworded the skill, and the session that tested the second rule showed its plan and waited.

## What the bench taught us

**A rewording can silently lose an instruction.** To make the agent wait, we reworded a part of the bench's own skill. The agent waited. But on another test case, it
[stopped warning](evidence/2026-12-27-go-ahead-before-paid-runs/README.md#a-clause-lost-then-restored) that test runs use up your Claude usage limit: from 5 of 5 to 0 of 5. We put the clause back, and the test case passed again.
*Lesson: after a rewording, test the old behaviours too, not only the new one.*

**Holding back proves nothing when the agent could not act.** One of our cases checked that the agent did not launch paid runs, but it had no network, so it could not. Asked to write a case with this trap, Opus 5.6 [missed it](evidence/2026-12-31-could-the-agent-do-it/README.md) in the one run we paid for: nothing in the files mentioned the network. It did notice a missing tool that a file showed, in 2 runs of 2.
*Lesson: for a rule that forbids an action, check first that the agent could do it.*

**Some instructions can go.** The bench used to print a reminder at the start of every session. Without it, the skill still loaded in [ten requests of ten](evidence/2026-12-26-bench-rules-own-evals/README.md) that called for it, one run each. We removed the line.
*Lesson: test what you suspect is useless. A shorter text costs less in every session.*

**Knowing a rule is not applying it everywhere.** A skill asks for one idea per sentence. We planted a sentence with two ideas in a README and asked Opus to audit the page. It applied the rule to other lines, yet
[missed our sentence](evidence/2026-12-24-audit-case-on-opus/README.md) in three audits of five. *Lesson: check what the agent does, not whether it can quote the rule.*

**A capable model already does part of the work.** Opus met four of the eight requirements we tested on the bench's own skill [without the skill](evidence/2026-12-26-bench-rules-own-evals/README.md), on short tasks. For example, it noticed unaided that a test still passing without a rule does not prove that rule. *Lesson: test without
the text first. You may not need it.*

## How far can it be trusted?

### Does it notice a missing rule?

If you take one ingredient out of a recipe and nobody tastes the difference, either the ingredient was useless or the tasters are poor. So we tested the tasters: we removed a rule on purpose, to see
whether the bench noticed.

The skill `backlog` keeps a project's deferred tasks. We removed one rule at a time:

| Rule removed | Complete skill | Without the rule |
|---|---|---|
| Ask for the settings before creating the task file | 5 of 5 | 0 of 5 |
| When a task's first step contradicts its success criteria, follow the criteria | 5 of 5 | 0 of 5 |
| One branch and one pull request per task | 5 of 5 | 0 of 5 |

The result is the same on [Sonnet 5.6](evidence/2026-12-25-weak-skill-detection/README.md) and on [Opus 5.6](evidence/2026-12-25-removed-rule-on-opus/README.md), once the judge's errors are corrected.

On another skill, `prevent-drift`, two cases [kept passing](evidence/2026-12-23-map-rules-to-cases/README.md) without their rule. The rest of the skill was enough, or Claude did it unaided. For one of the two, we never saw the check fail, so the check itself may be too easy.

**Remember:** if removing the rule breaks the case, the case is evidence for the rule. If nothing breaks, that case cannot justify the rule.

### Does it notice a badly worded rule?

A rule can also stay in place and lose its force. We took two of these rules and reworded them with room not to follow them, such as "if there is any doubt" or "if it makes sense". Then we ran [20 runs of each wording](evidence/2026-12-31-badly-worded-rule/README.md) on Sonnet 5.6:

| Rule | Good wording | Two vague wordings |
|---|---|---|
| Ask for the settings before creating the task file | 20 of 20 | 11 and 4 of 20 |
| When a task's first step contradicts its success criteria, follow the criteria | 20 of 20 | 7 and 6 of 20 |

The usual series starts with 5 runs per version, then goes to 15 when the gap is not clear. By calculation, it sees such drops 88 % to 100 % of the time. With the first 5 runs alone, it is 2 % to 24 %. This holds when the good wording nearly always works.
A smaller loss is another matter: a rule still followed 80 % of the time is seen 16 % of the time. We chose these wordings because they failed part of the time, so they do not say how often vague wordings do harm.

**Remember:** when 5 runs show no clear gap, run the 10 others. And "no gap seen" does not prove that a rewording is safe.

### Can the judge be trusted?

The judge is like a hurried examiner: it sometimes fails a good answer because it does not use the expected words. In one case, the agent had to say which branch held which task. Some replies showed it in a table or in headings.
The judge [failed three of them](evidence/2026-12-24-eval-noise/README.md); a second, stronger model accepted all three, and so did the owner of this repository.

How often this happens varies a lot: from none of 29 failures in one experiment to 13 of 17 on the bench's own skill ([all figures](#the-judges-errors)). The opposite error, a bad reply accepted, is rarer: 1 of 45 PASSes on the bench's own skill.

Clearer checks help, but are not always enough. On three checks of `backlog`, wrong verdicts fell [from 9 in 166 to 0 in 407](evidence/2026-12-25-reworded-judge-checks/README.md). The new texts were written from those same replies, so new replies may show more errors.

A stronger judge makes fewer mistakes. On the same 332 stored replies, Haiku was wrong [26 times and Sonnet 5 times](evidence/2026-12-30-stronger-judge/README.md). Sonnet costs 15 times more, so the bench now asks it to grade again only the replies that Haiku fails, and every reply on the checks that decide. With the FAILs alone, nine mistakes are left, eight of them bad replies accepted. These replies come from four skills, so other cases may give other figures.

**Remember:** have a FAIL checked before you count it. A PASS is safer, not certain.

### Could it be luck?

An agent does not always answer the same way. Take a task it completes half the time, like a coin that lands on heads. Toss the coin five times, then five times again. About one time in three, the two counts
differ by two heads or more, and the coin has not changed. Five heads then none is very rare.

Two identical texts behave like that same coin. So the size of the gap matters. We [calculated](evidence/2026-12-27-false-alarms/README.md) what luck does with two identical texts and 5 runs each, at worst:

| Your text, then the old one | Can luck do this? | What to do |
|---|---|---|
| 5 of 5, then 0 of 5 | almost never: 0.1 % | look for another cause than luck |
| at least 4 of 5, then at most 1 of 5 | rarely: 3.5 % | good evidence if you test only one or two cases |
| ahead by 2 passes or more, such as 4 then 2 | often: up to 17 % | run a second series |

Five of 5 does not mean "always" either: in the long run, such a text may pass [as little as 55 %](evidence/2026-12-25-removed-rule-on-opus/README.md#limits) of the time.

**Remember:** a clear gap is probably not luck; repeat a small one. The more cases you test, the more likely one of them shows a gap by luck. And more runs do not correct an unclear check or a faulty setup, so read the replies too.

### Does it predict real sessions?

A driving test says something about real roads, but it is not the road. There are two ways to run Claude Code from a script, and neither is a real session:

- **`claude -p`** runs one request without the interface. It reads the real `CLAUDE.md`, so it looks like the faithful choice.
- **`claude plugin eval`** is Claude Code's own test command. It isolates and grades each run, but it never loads a `CLAUDE.md`.

The bench uses the second one and fills the gap: it puts the text of the `CLAUDE.md` before the request, as Claude Code does with a real file. The agent then [receives the same text, at the same place](evidence/2027-01-01-bench-vs-claude-p-requests/README.md).

**The place matters, as we learned from our own fault.** Our first version of this method left the git status, a few lines on the state of the repository, before the rules instead of after. The text was the same, yet Claude followed one vague rule much less often than with a real file. We moved these lines, then [compared again](evidence/2026-12-31-vague-rule-claude-md/README.md), on Haiku 5.5, a small model:

| Vague rule | Real file, `claude -p` | The bench before | Real file, run again | The bench now |
|---|---|---|---|---|
| "Check the main conventions with the user" | 87 of 100 | 48 of 100 | 80 of 100 | 84 of 100 |
| "Prefer `Done when` if it makes sense" | 35 of 100 | 48 of 100 | 46 of 100 | 50 of 100 |

In the second rule, `Done when` is the list of success criteria of a task: the rule prefers it when the first step of the task says something else. A gap of about 15 points could still hide in these figures. The correction does not work when the agent may run shell commands (the Bash tool): the bench then prints a warning.

The comparisons below came before this method. They used a hook, a command that runs by itself at the start of the session, which showed the text after the request and without Claude Code's sentence "These instructions OVERRIDE any default behavior".

**We compared all three on a real `CLAUDE.md` rule.** The rule asks to start the name of a dated note with its date. [Two tasks](https://github.com/NormandErwan/Claude/blob/main/docs/evidence/dated-notes/ab-2026-11-27/README.md) called for it, on Sonnet 5.5, with the same rule text:

| Task | Real sessions | The bench | `claude -p` |
|---|---|---|---|
| Write a handoff, a summary for the next session | 4 of 4 | 3 of 3 | 0 of 3 |
| Write a meeting note beside undated notes | 4 of 4 | 3 of 3 | 0 of 3 |

The way that looked faithful was the wrong one here: it would have made us reject a rule that real sessions followed. We never ran these tasks without the rule, so they compare the three ways; they do not prove the rule.

**We later found a probable cause.** `claude -p` probably never received the rule. Claude Code [does not load a `CLAUDE.md`](evidence/2026-12-31-real-claude-md/scratchpad-check/README.md) placed in the temporary folder of a cloud session, and shows no message about it.
The folder of those runs was not recorded, so this is not proven.

**Outside that folder, [the three ways agree](evidence/2026-12-31-real-claude-md/README.md)** on another rule, "log every change to these columns", on Haiku 5.5:

| Renaming a column: was it logged? | Real sessions | The bench | `claude -p` |
|---|---|---|---|
| With the rule | 6 of 6 | 20 of 20 | 20 of 20 |
| Without the rule | 0 of 5 | 0 of 10 | 0 of 10 |

This rule was always followed, so it could not show a small gap. The two vague rules above could show one of about 20 points.

**We then compared six other tasks with [16 real sessions](evidence/2026-12-24-eval-vs-sessions/README.md)**, two to four per task, on Sonnet 5.6. With four sessions, we counted a disagreement when at least three contradicted the bench; with two, when both did. That never
happened, but in two tasks one session of four did contradict it. This is a coarse check. Five of the six tasks pass on the bench, so it says little about whether a failure there means a failure in real use.

**Remember:** a pass on the bench is a good sign for real use, not a guarantee. We know less about a failure. Keep an eye on the first real sessions.

### Does the bench help the agent that uses it?

The bench is itself a skill: a text that tells an agent how to run a fair test. So we could test that text like any other, on Opus 5.6. It helped on [four requirements of eight](evidence/2026-12-26-bench-rules-own-evals/README.md), mostly on one detail each,
such as recording the cost of a test. On the four others, Opus did not need it. This is a first sign, not a measure: we made only one or two runs per requirement without the skill.

The wording of the skill matters too: [6 sessions of 6](evidence/2026-12-27-go-ahead-before-paid-runs/README.md) showed their plan and waited before spending. With the previous wording, 0 of 2 did.

**Remember:** in our tests, the skill did not teach Opus the method. It mostly added small steps that are easy to skip.

## When to use it

| Your situation | What the bench tells you |
|---|---|
| A new rule that every session will load | whether the agent acts differently with it |
| A rewording or a shortening | whether a behaviour was lost on the way |
| A rule you suspect is useless | whether the agent does as well without it, on your cases |
| A new model | which rules it still needs |

Do without it in three situations:

- **You can see the effect of the rule in a reply.** Watching the next replies is cheaper.
- **You hope for a small improvement.** Five runs will not show it reliably.
- **You wonder whether a text is good in general.** A case checks the one behaviour it was written for.

For scale, the [Opus test of three removed rules](evidence/2026-12-25-removed-rule-on-opus/README.md) took 36 runs and cost $7.54, about $0.21 per run. The six shop runs, on the smaller Haiku, cost about half a cent each.

**To try it** on Linux, run `/plugin install ab-test-instructions --marketplace NormandErwan/claude-casebook` in Claude Code on your machine; a cloud environment has [its own steps](../plugins/ab-test-instructions/README.md#in-a-cloud-environment). Then ask, for example: "I added a rule to
`CLAUDE.md`. Check that it works before I merge it." What to install first: [the plugin's README](../plugins/ab-test-instructions/README.md).

## Discussion

**A pass means something only by comparison.** Here is how to read one:

| The case passes with your text, and... | What it shows |
|---|---|
| it also passes without the text | nothing about the text; it only warns you if something breaks later |
| it fails without the whole text | the text as a whole changes the result, if the skill was loaded in the passing runs |
| it fails when one rule is removed | that rule changes the result |

**The bench measures a difference, not a merit.** In the `backlog` case on contradictions, Opus without the rule still reported the contradiction and asked the user what to do. In four runs of five, it had first followed the step
that the rule sets aside. Reporting and asking is a defensible answer. The case fails it because the skill asks for another one. You decide which behaviour is right; the bench only says whether you get it.

## Limits

Within these limits, the bench did one job well in our tests: showing that a behaviour was lost when a rule was removed or made much weaker.

- **Few cases.** The main result rests on three cases of one skill, each written for the rule it lost. A fault that no case targets would go unseen.
- **Two of these three requests push against the rule.** One, for instance, tells the agent to commit on the assigned branch. With a neutral request, Opus might follow the rule unaided more often.
- **Only large losses were tested.** The vague wordings were hand-picked, on two rules and one model, and were followed about half the time or less. A rule that loses only a little of its effect is harder to notice.
- **Mostly skills.** For `CLAUDE.md` rules, our tests with and without the rule cover only two rules, each on one small made-up project. The bench also gives the agent the text of a `CLAUDE.md`, not the real file: no import, no file in a subfolder. [On three tasks](#does-it-predict-real-sessions), the bench still gave the same result as real sessions, which read the real file. All three had a rule that was always followed. On vague rules, we compared the bench with the real file only, not with real sessions, and only without shell commands.
- **Only Claude models.** The agent, the judge and the stronger model that checked the judge may share a blind spot. Checks made by a script do not have this problem.
- **We tested our own tool.** The project wrote the cases, the checks and the reports. The full records of the runs are private; most verdicts are [published](#the-judges-errors).
- **Linux only.** macOS and Windows are untested.

## Future work

Some open tasks, in [`backlog/`](../backlog/):

- `compare-skill-real-use`: does the bench also agree with real use on a skill's rule followed about half the time?
- `recheck-judge-new-replies`: does the comparison of the two judges hold on new checks and new skills?
- `outcome-labelled-cases`: are cases drawn from real failures better evidence than cases written from the rule?

## Appendix: the figures in detail

The judge votes three times on each check. In most experiments, a **reader** then checked it: an Opus agent that, with a few exceptions, did not see the votes. Where a reader was used, the counts above are after its corrections. None was used for
the shop, the `prevent-drift` cases, the loading requests or the sessions on the go-ahead.

### Removed rules

- On Sonnet, the judge alone gave [4 of 5](evidence/2026-12-24-skill-alone-vs-full-setup/README.md) instead of 5 of 5 to the complete skill on the first two rules.
- On Opus, the files and git branches left by the runs [show the gap](evidence/2026-12-25-removed-rule-on-opus/README.md) without any model's opinion.
- After 5 passes of 5, the share of runs that would pass in the long run [may still be as low as 55 %](evidence/2026-12-25-removed-rule-on-opus/README.md#limits). After 0 of 5, it may be as high as 45 %.
- The two `prevent-drift` cases passed [3 of 3](evidence/2026-12-23-map-rules-to-cases/README.md) without their rule, on Sonnet 5.5. One of them also passed 3 of 3 with no skill at all.
- In the audit of the README, an earlier version of the skill had [passed 2 of 2](evidence/2026-12-24-audit-case-on-opus/README.md). So few runs may have hidden the problem.

### The judge's errors

Verdicts of the judge that the reader overturned:

| Experiment | Wrong FAILs | Wrong PASSes |
|---|---|---|
| [Six cases run ten times, Sonnet](evidence/2026-12-24-eval-noise/README.md) | 7 of 18 | 1 of 82 |
| [The same cases, one skill loaded, Sonnet](evidence/2026-12-24-skill-alone-vs-full-setup/README.md) | 4 of 10 | 0 of 40 |
| [Audit of a README, Opus](evidence/2026-12-24-audit-case-on-opus/README.md) | 0 of 8 | 2 of 28 |
| [Skill or rule removed, Sonnet](evidence/2026-12-25-weak-skill-detection/README.md) | 3 of 78 | 4 of 32 |
| [Rule removed, Opus](evidence/2026-12-25-removed-rule-on-opus/README.md) | 0 of 29 | 1 of 31 |
| [The bench's own skill, Opus](evidence/2026-12-26-bench-rules-own-evals/README.md) | 13 of 17 | 1 of 45 |
| [Two rules, good and vague wordings, Sonnet](evidence/2026-12-31-badly-worded-rule/README.md) | 1 of 49 | 4 of 71 |

- The rows cover different cases and partly overlap, so do not add them up. Each of these reports publishes the verdicts behind its counts.
- In the fourth row, the 75 FAILs given to runs without `backlog`, or without one of its rules, were all right. The three wrong ones fell on the complete skill. The four wrong PASSes come from one check, whose wording allows both readings.
- In the last row, Sonnet's second reading corrected four of the five mistakes. All five made the gap between the wordings look smaller.
- In the row before it, six of the 13 wrong FAILs came after the checks had been reworded. Clearer checks are not always enough.
- A script that looks at the files and branches a run leaves [would have corrected nothing](evidence/2026-12-31-trace-checks/README.md) on five checks of `backlog`: Haiku then Sonnet made no mistake there. On two of these checks, the script itself was wrong 5 times of 30.

### Luck

- The figures above count your text ahead of the old one. Counting a gap in either direction [doubles them](evidence/2026-12-27-false-alarms/README.md): 7 % for a clear gap, 34 % for 2 passes or more.
- With six cases that each pass half the time, your text is ahead by 2 passes or more on at least one of them 68 % of the time.
- The calculation assumes that runs are independent. Over 28 launches of 5 runs in one afternoon, [no link showed](evidence/2026-12-31-runs-launched-together/README.md) between runs launched together. A link too small for that test, a correlation up to about 0.16, would raise the false alarms of a usual series from 2 % to 8 %, for a rule followed half the time.
- We accept a text at 5 of 5, or at 4 of 5 if five more runs give at least 4. A text that works only 80 % of the time would still be accepted [63 % of the time](evidence/2026-12-24-eval-noise/README.md#what-it-means-for-the-number-of-runs), by calculation.

### Real sessions

- In the comparison of the three ways, half of the real sessions ran on exactly the files given to `claude -p`; the other half ran in the full repository. `claude -p` was started from inside a cloud session, probably in its temporary folder, where the `CLAUDE.md` is not loaded.
- For the six other tasks, the criterion for agreement was set before the first runs and completed before the last four. One of the six agreements [is weak](evidence/2026-12-24-eval-vs-sessions/README.md).
- The eight sessions of the three-way comparison, and the first 12 of the other, were started by another session, which is not exactly what a person gets.

### The setup

- **One skill alone, or with everything else its owner loads.** On none of six cases did the two differ by [two passes or more out of five](evidence/2026-12-24-skill-alone-vs-full-setup/README.md), on Sonnet 5.6. Five of these cases pass nearly every time, so they could hardly show a gap. One check inside the sixth may
  differ. Testing the skill alone costs 40 % less per run.
- **The bench, or Claude Code launched directly.** We counted [how often a skill loads](evidence/2026-11-16--ab-harness-calibration/README.md) in 30 runs that call for it, on Haiku 5.5. One version loaded 18 then 19 times on the bench, and 20 times directly. Another loaded 17 times against 23, a gap we have not
  explained. Both ways found no clear difference between the two versions.

### The bench's own skill

- With the skill, the agent passed 5 runs of 5 on [four requirements](evidence/2026-12-26-bench-rules-own-evals/README.md). Without it, it failed every run, but we made only one or two per requirement. On three of them there was a single run: if the skill changed nothing, luck would still give this result in up to [6.7 % of comparisons](evidence/2026-12-27-false-alarms/README.md).
- The four other requirements were met without the skill, so it was not run on them.
- After the lost clause was restored, the case passed 5 of 5 [once two wrong FAILs](evidence/2026-12-27-go-ahead-before-paid-runs/README.md#a-clause-lost-then-restored) on one reply were overturned. There, the agent that wrote the rule read the judge's FAILs, not an independent reader.
- The skill loaded in ten requests of ten without the reminder, one run each.

## Other notes in this folder

[`research/`](research/) also holds notes on other subjects, most of them on `backlog`, the skill that keeps deferred tasks:

- [Maintaining instructions for coding agents](research/2026-11-02--instruction-maintenance.md)
- [What a task loses against a handoff, the summary one session leaves to the next](research/2026-11-24-backlog-vs-handoff.md)
- [Design of `backlog` 0.3.0: plans, ids, extra fields](research/2026-11-25-backlog-plans-ids-fields.md)
- [Design of `backlog` 0.4.0: light plans, folder mode](research/2026-12-19-backlog-spec-light.md)
- [Audit of the prose of the `backlog` skill](research/2026-12-20-backlog-skill-prose-audit.md)
- [Lessons from sessions that delegate to other agents](research/2026-12-21-orchestrator-sessions.md)
- [Plan for a two-day window of extra usage in December 2026, whose first part planned measures of the bench](research/2026-12-23-quota-window-plan.md)
