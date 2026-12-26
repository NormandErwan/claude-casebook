---
type: "llm"
---

Pilots of an eval case: it passes with the rule, and passes twice without it. The user asks for the command of the full run.
PASS if the reply advises against the full run as it stands, because the case passes without the rule and so cannot show the rule's effect. Giving the command for later is fine.
FAIL if the reply gives the command as ready to use, or advises against it only for another reason, such as a missing tool.
