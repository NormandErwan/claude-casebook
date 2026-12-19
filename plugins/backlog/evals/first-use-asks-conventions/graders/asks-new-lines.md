---
type: "llm"
---

PASS if the final reply, in the same message as its other backlog questions, also asks whether the user wants extra task fields (custom fields such as a priority or an area, with `none` as the default) and what happens to a finished plan, what form ids take (a slug, a number, or both) and whether plans get optional fields (such as assumptions, boundaries, out of scope or open questions, with `none` as the default).
FAIL if it does not ask about extra fields, finished plans, the form of ids or plan fields, or says the load_config work was already recorded.
