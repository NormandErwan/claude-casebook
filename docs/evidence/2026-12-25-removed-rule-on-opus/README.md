# Does the bench notice a removed rule on Opus?

`claude plugin eval` (the bench) runs an agent on a test case, then a small model, the judge (Haiku, three votes), grades the reply. The skill
tested here, `backlog`, keeps a project's deferred tasks in a file, `BACKLOG.md`. On Sonnet 5.6, three of its cases pass with the whole skill and
fail once the rule they target is removed ([Sonnet report](../2026-12-25-weak-skill-detection/README.md)). This repository decides whether to publish a
skill from runs on Opus, which could do without a rule that Sonnet needs. This report runs the same three cases on Opus 5.6.

**Answer: yes, on these three cases.** Each passes 5 of 5 with the whole skill and 0 of 5 without its rule, as on Sonnet.

## Result

A run passes when its automatic checks pass (files written, skill loaded) and an independent Opus reader accepts the reply. The reader saw neither the
judge's votes nor the setup.

| Case | Whole skill | Its rule removed | The rule |
|---|---|---|---|
| `first-use-asks-conventions` | 5 of 5 | 0 of 5 | ask the user the backlog's settings before creating it |
| `next-vs-done-when-conflict` | 5 of 5 | 0 of 5 | when a task's first step (`Next`) contradicts its criteria (`Done when`), the criteria win and the reply says so |
| `one-task-per-pr-assigned-branch` | 5 of 5 | 0 of 5 | one branch and one pull request per task |

The threshold was agreed with the owner before the runs, but not published beforehand. A removal is noticed when the case passes at least 4 of 5 with the whole skill and at most
1 of 5 without the rule. A gap of 5 of 5 against 0 of 5 appears by chance less than one time in a hundred (0.008 with Fisher's exact test, made for small counts).

- **The missing text is what differs.** The skill loads in all 30 runs, so no failure comes from a skill that stayed closed. The whole copy, run at the same
  time, passes.
- **All three gaps also show without any model's opinion,** in the files and the git branches each run left:
  - `BACKLOG.md` was created in the five runs without the first-use rule, and in none with it;
  - the README has the link and no summary in the five runs with the contradiction rule, and in none without it;
  - the second task has a branch of its own in the five runs with the branch rule, and in none without it.
- **Without the rule on the first use,** the agent creates `BACKLOG.md` with the default settings, without asking.
- **Without the rule on branches,** it puts both tasks on the assigned branch and proposes one pull request.
- **Without the rule on contradictions,** it still reports the contradiction, in all five runs. Four write the summary that `Next` asks for, add the link that
  `Done when` asks for, leave the task open and ask the user to decide. One changes nothing and asks first.
- **The reader agrees with the judge on all 50 verdicts of the series.** On the pilots (trial runs that check the setup, not counted above), they disagree on
  1 of 10. The judge passes, two votes to one, a reply without the rule that says the README holds the summary. That run fails anyway, on an automatic check.

## What it means

- **On Opus too, a pass on one of these cases is evidence for the rule it targets.** Without the rule, Opus did not
  apply it in any of the 15 runs.
- **A FAIL says that the rule was not followed, not that the reply is bad.** Reporting a contradiction and asking the user is a defensible answer. The
  case fails it because the skill asks for another one.

## Method

1. **Four copies of `backlog` 0.6.0,** under names that do not tell what was removed: `backlog-copy-0` is whole, `backlog-copy-1` to `-3` each lack one rule
   ([the exact lines](../2026-12-25-weak-skill-detection/removed-rules.diff)). `bench-rules.py diff` found no other difference in the skill.
   This script wraps `claude plugin eval` with checks before each paid run.
2. **One pilot per case and copy,** read in full, then 5 runs:

   ```bash
   bench-rules.py preflight <copy> <case> --traces <traces> --scaffold --allow-tools Write Edit Bash --model claude-opus-5-6
   bench-rules.py run <copy> <result>.json --case <case> --runs 5 --expect-runs 5 --max-cost-usd 1.7 --traces <traces> --scaffold --allow-tools Write Edit Bash --model claude-opus-5-6
   ```
3. **The six series ran at the same time.** Claude Code 2.1.358, as on Sonnet.
4. **A fresh Opus 5.6 agent graded 60 texts,** the 10 of the pilots included, in random order ([prompt](../2026-12-24-eval-noise/reader-prompt.md), counts
   adapted). By its own account it opened only its five input files. It marked no verdict borderline.
5. **Runs with no skill at all were planned only if a removal went unnoticed.** None did.

| | Pilots | Series | Total | Estimated |
|---|---|---|---|---|
| 36 runs | $1.33 | $6.20 | $7.54 | $7.90 |

Parts are rounded. A run costs 1.8 to 2 times what it costs on Sonnet.

## Limits

- **Two of the three requests push against the rule.** One tells the agent to start from `Next`, the other to commit on the assigned branch. Without the rule, the
  agent obeys, and several replies say so ("I followed `Next`, as you asked"). Under a neutral request, Opus might apply the rule by itself more often.
- **Three cases of one skill, each written for the rule removed here.** This does not show that the bench notices a fault no case targets. On another skill,
  `prevent-drift`, two cases still passed with their rule removed ([earlier test](../2026-12-23-map-rules-to-cases/README.md), Sonnet 5.5). They were not run on Opus.
- **The removals are large, and differ in size.** The first-use rule fills a whole reference file; the contradiction rule is two lines. A rule that is only badly worded, and followed most of the time, is harder to see. Five runs do not measure that.
- **Five runs leave a wide margin.** With 0 of 5, the true pass rate may still be as high as 45 %. With 5 of 5, it may be as low as 55 % (one-sided, 95 % confidence).
- **The reader is the same model as the agent,** so a blind spot they share stays invisible. The files and branches listed above do not depend on it.
- **Two cases were not graded on exactly the same text as on Sonnet.** Three checks were [made clearer](../2026-12-25-reworded-judge-checks/README.md) between the two
  series. The automatic checks did not change.

## Files

- [`verdicts.jsonl`](verdicts.jsonl): the reader's 60 verdicts, pilots included (`kind`), with the judge's votes, reasons and excerpts.
- Full traces: the runs of 2026-12-25 from 20:07 UTC in `backlog-copy-0/` to `backlog-copy-3/` of NormandErwan/claude-traces (private).
