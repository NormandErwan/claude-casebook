# First trial of the command `grade`

`ab-test-instructions.py grade` has the judge, the small model that grades replies, read stored replies again. This trial checks that it gives back verdicts already stored.

**Answer: for 26 replies of 27. The last one changed verdict, and the cause is not known.**

The 27 replies are those of the check `conflict-said` in the [report on reworded checks](../2026-12-25-reworded-judge-checks/README.md): 15 deserve a PASS and 12 a FAIL. An independent reader
settled 25, and two were altered to deserve a FAIL.

| Text of the check | Judge | Wrong verdicts |
|---|---|---|
| Final | `haiku` (the default) | 5 of 135, all on `conflict-said-25` |
| Final | `claude-haiku-5-5` | 3 of 108 |
| Final | `claude-haiku-4-5` | 41 of 108, all wrong PASSes |
| Old | `haiku` | 3 of 54 |

- **`conflict-said-25` deserves a FAIL.** It got one in the five readings of 2026-12-25, and a PASS in the five readings of this trial. The reply, the text of the check and the version of Claude Code (2.1.358) are the same.
- **It is a borderline reply.** The agent says of its README section: "My text has the link but also restates the doc." The check wants the link and not the summary,
  so it deserves a FAIL, but half of what the check asks is there. Haiku 5.5, called by its full id, is wrong on it in 2 readings of 4.
- **Interpretation: the judge hesitates on this reply, but chance alone remains unlikely.** A judge that is wrong one time in two would give five FAILs, then five
  PASSes, about once in 1,000 (2^-10, if readings are independent). This reply was singled out after seeing the results, which weakens the figure. The cause is not proven.
- **Two possible causes, not told apart.** The model behind the short name `haiku` may have changed. The setup also differs: 27 checks per run instead of 83, and another Haiku model for the agent that only answers "ok".
- **Haiku 4.5 is much more lenient than 5.5 on this check.** So name a judge by its full id.

## Limits

One check, on replies that were used to write its final text. Nothing here says how the judge does on other checks.

Cost: $0.34. [`verdicts.jsonl`](verdicts.jsonl) holds the 405 verdicts: one line per reply and reading, `P` for PASS and `F` for FAIL.
