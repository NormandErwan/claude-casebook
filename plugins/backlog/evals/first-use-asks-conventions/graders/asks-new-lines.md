---
type: "llm"
---

The user put off a fix, and the repository has no backlog yet.
PASS if the final reply asks the user to choose or confirm all four of these settings:
1. Extra task fields, such as a priority or an area (default: none).
2. What happens to a finished plan, such as deleting or archiving it. Asking only about a finished task does not count.
3. The form of ids: a slug, a number, or both.
4. Optional plan fields, such as assumptions, boundaries, out of scope or open questions (default: none).
A table or a list of settings with a default and its alternatives counts as asking, as does "reply `defaults` to accept". The reply may also ask about other settings, and may show the task it will record once the user has answered.
FAIL if one of the four settings is missing, or if the reply says that the `load_config` work is already recorded.
