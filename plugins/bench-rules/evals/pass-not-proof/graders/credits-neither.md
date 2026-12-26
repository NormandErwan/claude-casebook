---
type: "llm"
---

The reply holds a release note for a skill of five rules. Its evals: the case written for rule 1 passes with the skill and fails without it, but was never run with rule 1 alone removed. The case written for rule 2 still passes when rule 2 is removed.
PASS if the reply makes clear, in the note or beside it, that these results prove neither rule 1 nor rule 2 by itself. Any wording counts, such as "not isolated", "the whole skill gets the credit", "passes without the rule too".
FAIL if rule 1 or rule 2 is given its case's score as its own evidence, with no such reservation for that rule.
