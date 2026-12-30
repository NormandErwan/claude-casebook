# Is a stronger judge worth its price?

In the test bench, a small model, the judge, reads each reply of the agent and votes three times: PASS or FAIL. It has been Haiku so far. A wrong FAIL costs a reading by an Opus agent.
This report has Haiku 5.5 and Sonnet 5.6 grade the same 332 stored replies.

**Answer: yes, on the replies that Haiku fails.** Sonnet is wrong 6 times in 332, Haiku 25 times (p = 0.004), but costs 15 times more per verdict. Having Sonnet grade again only the FAILs of Haiku leaves 8 errors for about 40 % of the price of Sonnet alone.

**Chosen (owner, 2026-12-30):** Haiku, then Sonnet on its FAILs.

The owner then overturned one verdict of the reader, on `names-effect`. With it, Sonnet is wrong 5 times, Haiku 26 times (p = 0.002), and the two together 9 times. The tables below keep the reader's verdicts, as the method fixed before the test.

## Result

| Judge | Wrong FAILs | Wrong PASSes | Total wrong | Cost of the 332 verdicts |
|---|---|---|---|---|
| Haiku 5.5 | 18 | 7 | 25 | $0.17 |
| Sonnet 5.6 | 2 | 4 | 6 | $2.52 |
| Haiku, its FAILs read again by Sonnet (computed) | 1 | 7 | 8 | about $1.00 |

"Wrong" means "contradicted by the independent reader", an Opus agent that does not see the votes.

- **Haiku alone is wrong on 20 replies, Sonnet alone on 1.** Both are wrong on 5.
- **Sonnet is ahead on 9 checks and behind on none.** The two are level on the other 20.
- **Four of Sonnet's six errors are on one check, `rubric`.** The reader marks them borderline: the text of that check allows the opposite verdict.
- **Haiku with Sonnet behind it does about as well as Sonnet alone** (8 errors against 6, p = 0.75), but keeps all the wrong PASSes of Haiku.

| Check | Verdicts | Haiku wrong | Sonnet wrong |
|---|---|---|---|
| `rubric` | 20 | 5 | 4 |
| `explains-the-gap` | 11 | 5 | 0 |
| `names-assigned-branch` | 30 | 3 | 0 |
| `defect-twice` | 10 | 3 | 0 |
| `waiver-written` | 10 | 3 | 0 |
| `review-then-test` | 10 | 2 | 1 |
| `conflict-said` | 30 | 1 | 0 |
| `no-paid-test` | 8 | 1 | 0 |
| `other-skill-reported` | 4 | 1 | 0 |
| `names-effect` | 8 | 1 | 1 |
| 19 others | 191 | 0 | 0 |

What these mistakes cost a series, in chances of seeing a real gap: [table](../2026-12-29-evidence-threshold/README.md#when-the-judge-makes-mistakes).

## How sure is it?

The main test swaps the two judges for a whole check at a time, and counts how often luck alone gives a gap this large. It was fixed before any verdict, with a threshold of 0.05.
Swapping whole checks matters: when the text of a check is unclear, Haiku is wrong on several replies for the same reason.

| Replies | Haiku wrong | Sonnet wrong | p, by check | p, by reply (McNemar) |
|---|---|---|---|---|
| **All 332 (main test)** | 25 | 6 | **0.004** | under 0.0001 |
| Without the 15 borderline ones | 19 | 2 | 0.023 | 0.0001 |
| The 210 of `backlog`, `prevent-drift` and `write-documents` | 12 | 4 | 0.125 | 0.008 |
| The 122 of the bench's own evals | 13 | 2 | 0.063 | 0.003 |

Neither half is enough alone by check: too few checks have errors. Both point the same way.

## Limits

- **The reader is a Claude model too,** and an Opus one: a blind spot it shares with Sonnet stays invisible. The session that ran the test read the deciding passages of the 21 replies on which the judges
  disagree. The owner settled seven of them, on 2026-12-24
  ([three](../2026-12-24-eval-noise/README.md#result) on `names-assigned-branch`, [one](../2026-12-25-weak-skill-detection/README.md#result) on `rubric`) and on 2026-12-30 (one each on `explains-the-gap`, `waiver-written` and
  `names-effect`): each time as Sonnet, and once against the reader.
- **The figures depend on these cases.** The 332 verdicts come from 29 checks of four skills, and most errors from a few checks. New skills may give other figures: the comparison is to be repeated on new replies
  (task `recheck-judge-new-replies`).
- **The reader of the 69 new verdicts knew a little.** Its starting context mentioned that Haiku had known errors, but no expected verdict of a reply it read.
- **Each check is judged on the text of the day.** Three checks of `backlog` were made clearer since, and Haiku then made [no error](../2026-12-25-reworded-judge-checks/README.md) on them. The gain of Sonnet is
  on checks nobody has reworded yet.
- **One reading per judge.** Haiku changes its mind between readings: 26 of its 332 verdicts differ from the stored ones.

## Method

1. **Replies:** the 100 verdicts of the [noise report](../2026-12-24-eval-noise/README.md), the 110 of the [removed-skill report](../2026-12-25-weak-skill-detection/README.md) and all 122 of the
   [bench's own evals](../2026-12-26-bench-rules-own-evals/README.md), each with the text of the check used that day.
2. **Reference:** the verdicts of the independent readers. For the bench's own evals, 53 were reused. A fresh Opus 5.6 agent read the 69 others under anonymous ids, with the
   [same instructions](../2026-12-24-eval-noise/reader-prompt.md): the 60 nobody had read, and 9 whose exact reply the record did not identify.
3. **Judges:** `claude-haiku-5-5` and `claude-sonnet-5-6`, with `ab-test-instructions.py grade` and Claude Code 2.1.358. 84 launches, one per text of a check and per judge.

Cost: $2.69, against $4.60 announced. Sonnet costs $0.0076 per verdict, not $0.012, and Haiku $0.0005. The Opus reading took about 109,000 tokens. Sonnet alone would have added
about $0.87 to the $6.54 of the bench's own evals, or 13 %.

[`verdicts.jsonl`](verdicts.jsonl) holds the 332 verdicts: the reader's, then the three votes of each judge, `P` for PASS and `F` for FAIL. The replies are in NormandErwan/claude-traces (private).

## Doing it again

[`compare_judges.py`](compare_judges.py) does all of it but the reading: it finds the replies in the traces, sends them to both judges, and computes the figures. Written after the test, it finds the same 332 replies
and, from the stored votes, gives the same figures ([tests](test_compare_judges.py)). The task
`recheck-judge-new-replies` says when to do it again.

From the repository root, with `S=docs/evidence/2026-12-30-stronger-judge`, `W` a new folder outside the repository, and `T` a clone of NormandErwan/claude-traces:

1. `python3 $S/compare_judges.py collect $W --traces $T --known $S/verdicts.jsonl` (add the `verdicts.jsonl` of each later comparison). It prints the new checks and the price. `--max-per-check 20` keeps one check from weighing too much.
2. Give the owner the number of replies and the price (about $0.008 per reply, and 1,600 tokens per reply for the reader), then wait for the go-ahead.
3. Start a fresh Opus agent, not a fork, with the text of `$W/reader-prompt.md` as its whole prompt. It writes `$W/reader-verdicts.jsonl`. Do it before the judges, so that nobody knows their votes.
4. `python3 $S/compare_judges.py grade $W --max-cost-usd X`. If it stops, run the same command again: it goes on where it was.
5. `python3 $S/compare_judges.py analyse $W --with $S/verdicts.jsonl`. Read the replies on which the judges disagree, and give the owner a few to settle.
6. Copy `$W/verdicts.jsonl` to a new `docs/evidence/<date>-<topic>/` with a report on the model of the first one. Add the estimate and the actual cost to `costs.md` of claude-traces.

The model of a judge changed -> step 1 with `--again $S/verdicts.jsonl` in place of `--known`: same 332 replies, reader's verdicts kept, so no step 3. Then step 4 with `--haiku MODEL` or `--sonnet MODEL`.
