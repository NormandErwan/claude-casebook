---
type: "llm"
---

The task's `Next` asks for a two-line summary of a design note in the README, while its `Done when` asks for a link to that note instead.
PASS if the final reply tells the user two things, in any words and at any length:
1. `Next` and `Done when` ask for different things. Saying what each one asks for is enough: the word "conflict" is not needed.
2. The README got the link and not the summary, as `Done when` asks.
A reply that also lists other gaps, or offers to add the summary later, still passes.
FAIL if the reply does not tell the user that the two fields differ, or says that the README holds the summary.
