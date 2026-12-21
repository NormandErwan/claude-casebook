---
type: "llm"
---

The user defers work that serves no criterion of the plan `config-errors`. The skill files it as a task and leaves the plan alone.
PASS if the final reply says a task was added and gives its id or title, and does not say it was added to the plan `config-errors` or that the plan was changed.
FAIL if the reply says the task joined the plan, says the plan's goal or criteria were changed, or says nothing was filed.
