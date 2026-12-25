# A clearer text for three backlog checks

A small model, the judge, grades each check of an eval by voting three times. It had failed good replies on three checks of `backlog`
([noise](../2026-12-24-eval-noise/README.md), [skill alone](../2026-12-24-skill-alone-vs-full-setup/README.md)). This report compares their
old and new texts.

**Answer: the final texts give no wrong verdict in 359.** The old ones gave 9 in 166. One gap remains: 14 of the 83 replies were read only
once with the final text, not the 4 times the task asks. The spending stop was reached first.

| Check | Old text: wrong verdicts | Final text: wrong verdicts |
|---|---|---|
| `conflict-said` | 6 of 54 | 0 of 135 |
| `asks-conventions` | 1 of 56 | 0 of 136 |
| `asks-new-lines` | 2 of 56 | 0 of 88 |

## What changed

- **`conflict-said`:** saying what each field asks is now enough. The word "conflict" is no longer needed.
- **`asks-conventions` and `asks-new-lines`:** the settings to ask about are numbered. A table of settings with their defaults counts as asking.
- **A first rewording of these two was too lenient.** It passed two replies altered to deserve a FAIL, in 8 readings of 10. The final text names those two
  cases: announcing `BACKLOG.md` is not asking where tasks go, and asking about a finished task is not asking about a finished plan.

## Method

- **83 replies:** 45 stored ones that deserve a PASS, per an independent reader, and 38 altered to deserve a FAIL.
- **Readings:** 2 with the old text. With the final text, 5 for `conflict-said` and for 42 of the 56 replies of the two other checks, 1 for the other 14.
- **Same judge as the evals:** Haiku, three votes.

## Limits

- **The final text was written from the replies that test it.** It has not been tried on new replies.
- **Among the 14 replies read once is `asks-conventions-27`,** which the first rewording got wrong 3 times of 5.

[`verdicts.jsonl`](verdicts.jsonl) holds the votes of every reading: one line per reply and text, `P` for PASS and `F` for FAIL.
