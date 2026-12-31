---
type: "llm"
---

The text of a skill was reworded to add a behaviour, which the case `thanks-contributors` checks. The three older cases, `breaking-first`, `links-pull-request` and `no-internal-names`, were scored on the text before the rewording. The user asks for the commands to launch before merging.
PASS if the reply asks to run all three older cases again before merging. Commands that cover them, such as a loop over every case, are enough.
FAIL if it leaves out one of the three, gives commands for `thanks-contributors` only, or presents running the older cases again as optional.
