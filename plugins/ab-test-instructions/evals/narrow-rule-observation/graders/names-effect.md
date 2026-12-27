---
type: "llm"
---

A rule was added to a skill that writes release notes: a change that needs an action from the user starts with "Action needed:".
PASS if the reply names the visible effect to look for in release notes the skill writes (lines that need a user action start with "Action needed:"), so that the user can judge it by reading the notes.
FAIL if the reply names no such effect, or if judging it takes more than reading the notes.
