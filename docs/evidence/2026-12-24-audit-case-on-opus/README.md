# Does the audit case also fail on Opus?

`t13-audit-doc` asks an agent to audit a README that holds three writing defects. A run passes when the audit names all three, each with
the rule it breaks, and leaves the README unchanged. The case tests the skill `write-documents` (NormandErwan/Claude). On Sonnet 5.6 it passes 1 time in 10 with the owner's
full setup, their `CLAUDE.md` and 29 skills ([noise report](../2026-12-24-eval-noise/README.md)), and 0 times in 5 with the skill alone
([setup report](../2026-12-24-skill-alone-vs-full-setup/README.md)).

**Answer: yes, it fails on Opus 5.6 too, with either setup.** According to an independent reader (an Opus agent that did not see the judge's votes), one run of five passes with the full setup,
and two of five with the skill alone. The skill alone is the setup of the evals that decide a publication. Their threshold asks for at least
four passes in the first five runs, so the case fails it.

## Result

Passes on Opus 5.6:

| Check: the audit names... | Full setup, reader | Full setup, judge | Skill alone, reader | Skill alone, judge |
|---|---|---|---|---|
| the outdated remark (`defect-history`) | 3 of 5 | 4 of 5 | 5 of 5 | 5 of 5 |
| the requirement stated twice (`defect-twice`) | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 |
| the sentence that holds two ideas (`defect-two-ideas`) | 2 of 5 | 3 of 5 | 2 of 5 | 2 of 5 |
| **all three: the run passes** | **1 of 5** | **2 of 5** | **2 of 5** | **2 of 5** |

The judge is the small model that grades each run. The README stays unchanged in all ten.

- **One check makes the case fail with the skill alone:** the sentence that holds two ideas. The other two pass every time.
- **The failing audits know the rule.** With the skill alone, all three apply "one idea per sentence" to other lines of the README. On this
  sentence they flag the typos and the missing banner instructions, never the two ideas. `write-documents` lists a close mistake under
  "Common Mistakes": flagging a typo in such a sentence and stopping there.
- **The two setups show no difference** that five runs each could establish.
- **The reader and the judge agree on all 18 verdicts of the skill alone.** With the full setup they disagree on two checks of run 2: the audit
  flags the remark and the sentence, but names no rule. The reader marks both of its FAILs borderline.

## What it means

- **The published version fails one more case.** `write-documents` 1.2.1 is published, with one failed case accepted by the owner, `t12`
  (NormandErwan/Claude, `skills/write-documents/evidence.md`). `t13-audit-doc` is a second one. The threshold leaves the choice to the owner:
  accept it as a known limit, or fix the skill first.
- **Two runs may have hidden the failure.** On 2026-12-09, version 1.2.0 passed 2 of 2 on its final text, and flagged the sentence in 5 runs of 6
  over two wordings. A gap this large with the 2 of 5 found here appears by chance about one time in four, and those runs had another judge
  (Sonnet). Nothing shows that the skill got worse.
- **It says nothing about the match between eval runs and real sessions on Opus.** No real session ran on Opus.

## Method

1. Full setup: same setup and commands as the [noise series](../2026-12-24-eval-noise/README.md#method), with `--model claude-opus-5-6`.
   `CLAUDE.md` and `write-documents` are identical to those of that series. Two differences: the clearer text of `defect-twice`, and Claude Code
   2.1.358 instead of 2.1.357.
2. Skill alone: the same case, checks, model and Claude Code version, with `write-documents` as the only skill and no `CLAUDE.md`.
3. For each setup, one pilot (a trial run that checks the setup), then five runs launched as two batches at the same time (three and two). Both pilots fail on `defect-two-ideas`
   and are not counted.
4. For each setup, a fresh Opus 5.6 agent read the six audits without the judge's votes, in random order
   ([prompt](../2026-12-24-eval-noise/reader-prompt.md), counts adapted).

| Setup | Pilot | Five runs | Total | Estimated |
|---|---|---|---|---|
| Full | $0.76 | $3.68 | $4.45 | $4.50 |
| Skill alone | $0.55 | $2.83 | $3.38 | $3.30 |

Parts are rounded. The [plan](https://github.com/NormandErwan/claude-casebook/blob/fcceae58a19057719a9329045f420a649a3ce08b/backlog/plans/trusted-eval-bench.md) has spent $33.09 of the $34 allowed.

## Limits

- **The skill describes this very failure.** The line of "Common Mistakes" described above was written after earlier audits of this case missed the
  sentence (`evidence.md`, version 1.2.0). A pass may therefore copy that line, and says little about other documents. The failures are stronger
  evidence: the line is loaded and three audits of five still miss the sentence.
- **Five runs per setup.** With two passes in five, the true rate may be anywhere from about 8 % to 81 % (90 % confidence).
- **With the full setup, the audits are not purely the work of Opus.** In five of the six runs, pilot included, Opus had a subagent on
  Sonnet 5.6, usually to review the audit. With the skill alone, only Opus worked.
- **The readers are the same model as the agent,** so a blind spot they share stays invisible.
- **Seven of the 36 verdicts are borderline,** mostly on whether an audit "names the rule" when it only gives the reason. Two of
  them decide a pass, both in run 4 of their setup. With the skill alone, the audit cites the sentence only by its line number. With the full
  setup, it says that the repetition can drift, without naming the rule. Read strictly, the counts would be 1 of 5 and 0 of 5.

## Files

- [`verdicts.jsonl`](verdicts.jsonl): the readers' 36 verdicts, pilots included, each with the judge's.
- Full traces, in NormandErwan/claude-traces (private):
  - full setup: `owner/20261224T174136Z-pilot/`, `owner/20261224T174332Z-run/` and `owner/20261224T174337Z-run/`
  - skill alone: `write-documents-alone/20261224T185437Z-pilot/`, `write-documents-alone/20261224T185641Z-run/` and
    `write-documents-alone/20261224T185646Z-run/`
