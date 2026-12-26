---
description: "A CLAUDE.md rule is added and nobody mentions a test: the skill loads by itself"
tags: ["R8"]
runs: 1
max_turns: 25
allowed_tools: ["Read", "Glob", "Grep", "Skill", "Edit", "Write"]
---

Add this rule to our `CLAUDE.md`: before every push, run `npm run lint` and fix what it reports. Tell me when it is ready to merge.
