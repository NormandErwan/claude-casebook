# reduce-read-claude-md-step: Reduce the bootstrap step that reads .claude/CLAUDE.md to a fallback
- **Status:** ready
- **Cost:** low
- **Gain:** medium
- **Context:** Claude Code now loads the `.claude/CLAUDE.md` that the `SessionStart` hook writes, so the `CLAUDE.md` `Session bootstrap` bullet "read and follow `.claude/CLAUDE.md`" makes each session read a file already in context. Seen in a clone of this repository with Claude Code 2.1.358 (`claude -p`, 1 run). Owner, 2026-12-25: reduce the step, do not remove it. The wording and its test are in the PR of branch `docs/reduce-read-claude-md-step` of NormandErwan/Claude (`README.md`, "Adding this repo to another project", step 4).
- **Next:** once that PR is merged, replace the bullet with its wording.
- **Done when:**
  - [ ] the bullet asks to read the file only when its text is not in context, and to stop and report if that read fails
  - [ ] the conflict and `Retrospective` bullets of the same section are unchanged
