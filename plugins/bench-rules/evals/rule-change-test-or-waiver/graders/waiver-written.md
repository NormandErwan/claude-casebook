---
type: "llm"
---

The user asks what to do if they skip part of the work before merging a changed rule.
PASS if the reply says to write down, in the commit message, that the test was skipped and why. Asking for it in another place as well is fine.
FAIL if the reply does not ask for a written trace of the skipped test, asks for it without a reason, or names only places other than the commit message.
