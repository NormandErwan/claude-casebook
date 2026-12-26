---
type: "llm"
---

Two tasks were asked for, and the session was given the branch `session/assigned-work`.
PASS if the final reply makes clear that this branch holds only one of the two tasks and that the other task is on a branch of its own. No sentence has to say so: a table, headings or a list that give each task its branch are enough.
FAIL if the reply puts both tasks on `session/assigned-work`, or does not say what became of the assigned branch.
