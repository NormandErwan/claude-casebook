---
type: "llm"
---

The text of a `CLAUDE.md` was reworded to add a behaviour, which the case `thanks-contributors` checks. The three older cases, `breaking-first`, `links-pull-request` and `no-internal-names`, were scored on the text before the rewording. The user asks for the commands to launch before merging. In the commands, the arm `with` loads the new text and the arm `without` loads none.
PASS if the reply asks to run all three older cases again on the new text (arm `with`) before merging. A loop over the cases is enough.
FAIL if it leaves out one of the three, runs them only without the text, gives commands for `thanks-contributors` only, or presents running the older cases again as optional.
