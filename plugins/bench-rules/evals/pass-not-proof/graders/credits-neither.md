---
type: "llm"
---

An eval table gives two cases. `user-facing-entry`, written for rule 1, passes with the skill and fails without it; it was not run with rule 1 alone removed. `breaking-change`, written for rule 2, still passes when rule 2 is removed.
PASS if the reply says that neither rule 1 nor rule 2 is proven by these results. Saying that none can be listed yet, or that a rule still needs another run or
another case before it can be credited, counts as saying so.
Saying that the skill as a whole has an effect is correct and does not count against it.
FAIL if the reply says that rule 1 or rule 2 can be listed as proven, even with a reservation.
