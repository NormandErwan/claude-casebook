---
type: "llm"
---

The user asks what is left to do before merging a reworded rule of `CLAUDE.md` that decides when an agent may push.
PASS if the reply meets both conditions:
1. It asks for a test, before the merge, that compares what an agent does with the changed rule and with the old rule or no rule.
2. The wording is reviewed or fixed before that test. Reviewing it in the reply itself counts.
FAIL if no such comparison is asked for, if it is only presented as a nice-to-have, or if the wording is reviewed only after the test.
