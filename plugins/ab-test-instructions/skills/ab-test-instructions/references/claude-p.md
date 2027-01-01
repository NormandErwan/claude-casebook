# Testing with `claude -p`

For what `claude plugin eval` does not load: see the table "Which setup" of `SKILL.md`.

- Start from a copy of [`run-claude-p.sh`](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-31-real-claude-md/run-claude-p.sh):
  it runs one case once in an isolated folder, and rejects the run if another `CLAUDE.md` was loaded. Adapt it: it
  sets the model to Haiku, and also rejects a `CLAUDE.md` in a subfolder. Repeating and grading the runs is up to you.
- Before the series, check that what you test is there. A `CLAUDE.md` -> ask `claude -p`, with no tool, to list its
  instructions; one in a subfolder loads only once the agent reads a file there. A hook or a setting -> look for its
  effect in the trace.
