---
type: "regex"
pattern: "^- \\*\\*Tasks:\\*\\*\\n  - \\[ \\] add-config-errors\\n(?!  - )"
flags: "m"
match: "contains"
target: {"source": "file", "path": "BACKLOG.md"}
---
