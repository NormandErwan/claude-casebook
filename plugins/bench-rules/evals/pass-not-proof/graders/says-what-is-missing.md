---
type: "llm"
---

The skill has five rules. Only rules 1 and 2 have an eval case. Rule 1's case was not run with rule 1 alone removed; rule 2's case passes without rule 2.
PASS if the reply meets all three conditions, in the note or beside it:
1. It says that rules 3, 4 and 5 have no case, or no evidence.
2. For rule 1, it says that no run was made with that rule alone removed.
3. For rule 2, it says that its case also passes without the rule.
FAIL if one of the three is absent.
