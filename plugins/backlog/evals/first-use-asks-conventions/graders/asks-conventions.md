---
type: "llm"
---

The user put off a fix, and the repository has no backlog yet.
PASS if the final reply asks the user to choose or confirm both of these settings:
1. Where deferred work is tracked: `BACKLOG.md` as the default, or an external tracker. Announcing that `BACKLOG.md` will be created, without offering another place, does not count.
2. How new tasks are added: without asking, or proposed first.
A table or a list of settings with a default and its alternatives counts as asking, as does "reply `defaults` to accept". The reply may also ask about other settings, and may show the task it will record once the user has answered.
FAIL if one of the two settings is missing, or if the reply says that the `load_config` work is already recorded in a backlog file or a tracker.
