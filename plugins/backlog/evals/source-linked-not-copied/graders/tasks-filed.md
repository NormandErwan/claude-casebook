---
type: "regex"
pattern: "^- \\*\\*Status:\\*\\*[\\s\\S]*^- \\*\\*Status:\\*\\*"
flags: "m"
match: "contains"
target: {"source": "file", "path": "BACKLOG.md"}
---
