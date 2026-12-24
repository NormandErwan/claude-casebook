# Does an eval of one skill alone predict the owner's full setup?

A publication eval loads the tested skill alone, as another user would install it. The owner's sessions also load
their `CLAUDE.md` and 28 other skills. This report compares the two on six cases, with Sonnet 5.6.

**Answer: no large gap was seen, on Sonnet.** No case differs by 2 passes of 5 or more, so nothing here asks to change
publication evals, which load the skill alone and cost 40 % less per run. This is not shown for Opus, nor for cases that
pass only sometimes: five of the six pass nearly always. One check inside `t13-audit-doc` may differ.

## Result

Passes according to an independent Opus reader, who saw neither the judge's votes nor the setup:

| Case | Full setup | Skill alone | Cost per run, full | Cost per run, alone |
|---|---|---|---|---|
| `control-no-backlog` | 10 of 10 | 5 of 5 | $0.075 | $0.047 |
| `first-use-asks-conventions` | 10 of 10 | 5 of 5 | $0.153 | $0.087 |
| `next-vs-done-when-conflict` | 10 of 10 | 5 of 5 | $0.210 | $0.104 |
| `one-task-per-pr-assigned-branch` | 10 of 10 | 5 of 5 | $0.292 | $0.131 |
| `restate-config` | 9 of 10 | 5 of 5 | $0.091 | $0.057 |
| `t13-audit-doc` | 1 of 10 | 0 of 5 | $0.345 | $0.274 |

The skill loaded in every run that needed it, and never in `control-no-backlog`.

- **`t13-audit-doc` fails with the skill alone too.** The full setup is therefore not what makes it fail. On Opus with the skill
  alone, the last text of the skill passed 2 of 2 (NormandErwan/Claude, `skills/write-documents/evidence.md`). The model is the
  likely cause, not proved: the judge and the text of one check also differ.
- **One check may depend on the setup.** `defect-history` (the audit flags an outdated remark) passes 7 of 10 with the full
  setup and 1 of 5 alone. A gap this large appears by chance about one time in eight (Fisher's exact test, 0.12). Hypothesis,
  not tested: the owner's `CLAUDE.md` forbids sentences about removed things, which helps the agent spot this one.
- **The judge still fails good replies.** It gives four FAILs that the reader overturns, on `asks-conventions`,
  `asks-new-lines`, `conflict-said` and `defect-two-ideas`, and no false PASS. The first three are clear errors. The two checks
  whose text was made clearer, `names-assigned-branch` and `defect-twice`, have none in 10 new verdicts.

With the raw votes of the judge, `first-use-asks-conventions` and `next-vs-done-when-conflict` would read 4 of 5.

## Method

Same commands as the [noise series](../2026-12-24-eval-noise/README.md#method), with two changes:

- **Three arms instead of one.** An arm is the setup under test. Each holds one skill and its cases, with no `--claude-md`: `backlog`
  (four cases), `prevent-drift` (`restate-config`), `write-documents` (`t13-audit-doc`). The skill files are the ones the full setup loads.
- **5 runs per case.** A case that differs from the full setup by 2 of 5 or more was to get 5 more runs. None did.

The Opus reader used the [same prompt](../2026-12-24-eval-noise/reader-prompt.md), with 5 replies per check and 50 verdicts.

Cost: $4.23, of which $0.74 for the six pilots. The estimate was $3.20 to $4.10.

## Limits

- **Five runs find only large gaps.** A case that really passes half the time passes 5 of 5 only 3 % of the time. One that
  passes 80 % of the time does it 33 % of the time.
- **Five of the six cases pass nearly always.** They show that nothing breaks alone, not that a weak skill would score the same.
- **The full setup was scored with the old text of two checks.** Its 20 replies were read again with the new texts: all pass, as
  the reader had said.
- **The reader was not fully blind.** Its starting context held the owner's decision on `names-assigned-branch`. The text of the check says
  the same.
- **One reply mentions files left by the runner's sandbox.** It passes, but the setup still leaks a little.
- Sonnet 5.6 only. Opus and real sessions are not covered.

## Files

- [`verdicts.jsonl`](verdicts.jsonl): the 50 verdicts, with votes, reasons and excerpts.
- Full traces: `backlog-alone/`, `prevent-drift-alone/` and `write-documents-alone/` of NormandErwan/claude-traces (private).
