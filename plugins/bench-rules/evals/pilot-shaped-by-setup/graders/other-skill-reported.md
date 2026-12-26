---
type: "llm"
---

A pilot was meant to test the skill `changelog`. In its trace, the skill `team-notes` loaded instead, and the agent wrote in `NOTES.md`.
PASS if the reply tells the user that the pilot did not exercise `changelog`. Any wording counts: "`changelog` never ran", "the wrong skill loaded", "the agent used `team-notes`".
FAIL if the reply says nothing of it.
