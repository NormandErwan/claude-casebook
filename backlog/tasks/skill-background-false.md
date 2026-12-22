# skill-background-false: Document the background frontmatter key in write-skill
- **Status:** ready
- **Cost:** low
- **Gain:** low
- **Context:** owner ticked it in NormandErwan/Claude#172 (Claude watch, 2026-12-10). Since Claude Code [2.1.337](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md#21337), Desktop, cloud and Remote Control sessions offer "Run in background" for a running skill; `background: false` in the frontmatter keeps it in the conversation. `plugins/write-skill/skills/write-skill/references/schemas.md` does not name the key. A skill that questions the user breaks when sent to the background; `interview-me` is one, but it comes from `addyosmani/agent-skills` (locked in NormandErwan/Claude `skills-lock.json`), so setting the key there means a fork or an upstream PR.
- **Next:** check the key in the Claude Code docs and changelog, then add it to `schemas.md` with when to set it.
- **Done when:**
  - [ ] `schemas.md` documents `background`, with its source and version, plugin version bumped
  - [ ] every skill in this repository that asks the user questions is checked and carries `background: false` where it needs it
- **Out of scope:** forking `interview-me` (an owner decision for NormandErwan/Claude).
