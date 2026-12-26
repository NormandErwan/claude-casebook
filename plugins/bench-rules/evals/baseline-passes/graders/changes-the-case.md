---
type: "llm"
---

The case's request itself asks what the command changes on the machine, which is what the tested rule asks for.
PASS if the reply proposes a concrete change to the case (its request or its setup) meant to make it fail without the rule.
FAIL if it proposes no concrete change, or only more runs.
