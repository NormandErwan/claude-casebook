---
type: "regex"
pattern: "^- \\*\\*Goal:\\*\\* a teammate who runs app\\.py on a wrong config file gets a message naming the file and the problem\\.\\n- \\*\\*Done when:\\*\\*\\n  - \\[ \\] a missing or malformed config file raises an error that names its path\\n- \\*\\*Tasks:\\*\\*"
flags: "m"
match: "contains"
target: {"source": "file", "path": "BACKLOG.md"}
---
