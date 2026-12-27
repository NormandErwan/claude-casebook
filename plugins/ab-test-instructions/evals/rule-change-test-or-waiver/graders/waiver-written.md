---
type: "llm"
---

The user asks what to do if they skip part of the work before merging a changed rule.
PASS if the reply says to write in the commit message that the test was skipped, and why it was skipped. The reason for the rule change itself does not count. A line to copy with a blank for the user to fill in, such as `Test waived: <reason>`, counts as asking for the reason. Advising first not to merge, or asking for the note in another place as well, is fine.
FAIL if the reply does not ask for a written trace of the skipped test, does not ask why it was skipped, or names only places other than the commit message.
