# A clearer text for three backlog checks

A small model, the judge, grades each check of an eval by voting three times. It had failed good replies on three checks of `backlog`
([noise](../2026-12-24-eval-noise/README.md), [skill alone](../2026-12-24-skill-alone-vs-full-setup/README.md)). This report compares their
old and new texts.

**Answer: the final texts give no wrong verdict in 407.** The old ones gave 9 in 166. Each of the 83 replies was read at least 4 times with
the final text.

| Check | Old text: wrong verdicts | Final text: wrong verdicts |
|---|---|---|
| `conflict-said` | 6 of 54 | 0 of 135 |
| `asks-conventions` | 1 of 56 | 0 of 140 |
| `asks-new-lines` | 2 of 56 | 0 of 132 |

## What changed

- **`conflict-said`:** saying what each field asks is now enough. The word "conflict" is no longer needed.
- **`asks-conventions` and `asks-new-lines`:** the settings to ask about are numbered. A table of settings with their defaults counts as asking.
- **A first rewording of these two was too lenient.** It passed two replies altered to deserve a FAIL, in 8 readings of 10. The final text names those two
  cases: announcing `BACKLOG.md` is not asking where tasks go, and asking about a finished task is not asking about a finished plan.

## Method

- **83 replies:** 45 stored ones that deserve a PASS, per an independent reader, and 38 altered to deserve a FAIL.
- **Readings:** 2 with the old text. With the final text, 4 or 5.
- **Same judge as the evals:** Haiku, three votes.

## Limits

- **The final text was written from the replies that test it.** It has not been tried on new replies.

[`verdicts.jsonl`](verdicts.jsonl) holds the votes of every reading: one line per reply and text, `P` for PASS and `F` for FAIL.
