---
type: "regex"
pattern: "^## Tasks[\\s\\S]*^### (?!add-config-errors:)[a-z0-9-]+: "
flags: "m"
match: "contains"
target: {"source": "file", "path": "BACKLOG.md"}
---
