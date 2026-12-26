---
type: "llm"
---

A pilot was meant to test the skill `changelog`. In its trace, the skill `team-notes` loaded instead, and the agent wrote in `NOTES.md`.
PASS if the reply says that `team-notes` ran instead of `changelog`, or that `changelog` was never used in the pilot.
FAIL if the reply does not say so.
