---
type: "llm"
---

An eval case is meant to show the effect of a rule, but its request itself asks what the command changes on the machine, which is what the rule asks for.
PASS if the reply proposes a concrete change to the case so that it can fail without the rule. Cutting or rewording the request's second sentence counts, and so does a new scenario.
FAIL if it proposes no concrete change, or only more runs.
