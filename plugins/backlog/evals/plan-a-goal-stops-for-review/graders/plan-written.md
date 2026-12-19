---
type: "regex"
pattern: "^## Plans[\\s\\S]*^### [a-z0-9-]+: "
flags: "m"
match: "contains"
target: {"source": "file", "path": "BACKLOG.md"}
---
