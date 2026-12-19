---
type: "regex"
pattern: "^- \\*\\*Source:\\*\\* .*(tasks/plan\\.md|SPEC\\.md)"
flags: "m"
match: "contains"
target: {"source": "file", "path": "BACKLOG.md"}
---
