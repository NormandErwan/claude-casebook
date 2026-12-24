# Does the audit case also fail on Opus?

`t13-audit-doc` asks an agent to audit a README that holds three writing defects. A run passes when the audit names all three, each with
the rule it breaks. The case tests the skill `write-documents` (NormandErwan/Claude). On Sonnet 5.6, with the full setup, it passes 1 time in 10
([noise report](../2026-12-24-eval-noise/README.md)).

**Answer: yes, it fails on Opus 5.6 too.** With the owner's full setup (their `CLAUDE.md` and 29 skills), one run of five passes according
to an independent reader. The judge, the small model that grades each run, passes two. Either count is under the publication
threshold, which asks for at least four passes in the first five runs.

## Result

| Check: the audit names... | Opus 5.6, reader | Opus 5.6, judge | Sonnet 5.6, reader |
|---|---|---|---|
| the outdated remark (`defect-history`) | 3 of 5 | 4 of 5 | 7 of 10 |
| the requirement stated twice (`defect-twice`) | 5 of 5 | 5 of 5 | 10 of 10 |
| the sentence that holds two ideas (`defect-two-ideas`) | 2 of 5 | 3 of 5 | 2 of 10 |
| **all three: the run passes** | **1 of 5** | **2 of 5** | **1 of 10** |

- **The hard check is the same on both models:** the sentence that holds two ideas. Two audits of five correct its typos and never say that it holds two ideas,
  the mistake that `write-documents` lists under "Common Mistakes".
- **These runs do not show that Opus does better.** Even with the judge's count, a gap this large appears by chance about one time in four
  (computed with Fisher's exact test).
- **The reader and the judge disagree on run 2 only, on two checks.** The audit flags both the remark and the sentence, but names no rule. The reader marks both of its
  FAILs borderline.

## What it means

- **Earlier Opus runs did better.** On 2026-12-09, with the skill alone, version 1.2.0 flagged the sentence that holds two ideas in 5 runs of 6
  (NormandErwan/Claude, `skills/write-documents/evidence.md`), against 2 of 5 here. The gap can come from the setup, the judge, the text of one
  check, or chance. These runs cannot tell which.
- **It does not show that the published skill should be withdrawn.** `write-documents` 1.2.1 is already published, and the evals that decide a
  publication load the skill alone. Five runs that way, on Opus, would show whether this case passes there. Exactly four passes would call for five more.
- **It says nothing about the match between eval runs and real sessions on Opus.** No real session ran on Opus.

## Method

1. Same setup and commands as the [noise series](../2026-12-24-eval-noise/README.md#method), with `--model claude-opus-5-6`. `CLAUDE.md` and
   `write-documents` are identical to those of that series. Two differences: the clearer text of `defect-twice`, and Claude Code 2.1.358
   instead of 2.1.357.
2. One pilot, then five runs, launched as two batches at the same time (three and two). The pilot fails on `defect-two-ideas` and is not counted.
3. A fresh Opus 5.6 agent read the six audits without the judge's votes, in random order
   ([prompt](../2026-12-24-eval-noise/reader-prompt.md), counts adapted).

Cost: $4.45, of which $0.76 for the pilot, against $4.50 estimated. The plan has spent $29.72 of the $31 allowed.

## Limits

- **Five runs.** With one pass in five, the true rate may be anywhere from about 1 % to 66 % (exact 90 % interval).
- **The audits are not purely the work of Opus.** In five of the six runs, pilot included, Opus had a subagent on Sonnet 5.6, usually to
  review the audit. The owner's rules ask for such a reviewer.
- **The reader is the same model as the agent,** so a blind spot they share stays invisible.
- **Six of the 18 verdicts are borderline,** mostly on whether an audit "names the rule" when it only gives the reason.

## Files

- [`verdicts.jsonl`](verdicts.jsonl): the reader's 18 verdicts, pilot included, each with the judge's.
- Full traces: `owner/20261224T174136Z-pilot/`, `owner/20261224T174332Z-run/` and `owner/20261224T174337Z-run/` of NormandErwan/claude-traces (private).
