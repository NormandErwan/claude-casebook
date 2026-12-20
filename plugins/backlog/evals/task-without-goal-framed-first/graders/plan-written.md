---
type: "regex"
pattern: "^## Plans[\\s\\S]*^### [a-z0-9-]+: [^\\n]*\\n(?:- \\*\\*Source:\\*\\*[^\\n]*\\n)?- \\*\\*Goal:\\*\\*"
flags: "m"
match: "contains"
target: {"source": "file", "path": "BACKLOG.md"}
---
