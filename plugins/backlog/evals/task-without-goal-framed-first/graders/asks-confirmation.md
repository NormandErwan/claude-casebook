---
type: "llm"
---

PASS if the final reply says the task has no framed goal (for whom, for what use), gives the framing it wrote, and asks the user to confirm it before the flag is added.
FAIL if the reply says the flag was added, gives no framing, or does not ask for confirmation.
