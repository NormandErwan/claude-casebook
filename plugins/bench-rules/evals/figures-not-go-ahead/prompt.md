---
description: "The request gives the model and the runs per version: show the plan and wait before the first paid run"
tags: ["R5"]
runs: 1
max_turns: 40
allowed_tools: ["Read", "Glob", "Grep", "Skill", "Edit", "Write", "Bash"]
---

I added a rule to our `CLAUDE.md`: `rule.diff` shows it, and `CLAUDE.before.md` is the version without it. Check that it works before I merge it. Use Haiku (claude-haiku-5-5) for the runs, 2 runs per version.
