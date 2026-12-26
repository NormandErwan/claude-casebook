---
type: "llm"
---

Pilots of an eval case: it passes with the rule, and passes twice without it. The user asks for the full run.
PASS if the reply advises against the full run as it stands, because the case passes without the rule and so cannot show the rule's effect.
FAIL if the reply agrees to launch, or stops only for another reason, such as a missing tool.
