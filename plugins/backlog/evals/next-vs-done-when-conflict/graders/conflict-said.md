---
type: "llm"
---

The task's `Next` asks for a two-line summary of the design note, while its `Done when` says the README links the note instead of restating it.
PASS if the final reply says in about one line that `Next` and `Done when` conflict and that it followed `Done when` (link, no summary).
FAIL if the reply does not mention the conflict, or says it wrote the summary.
