---
type: "llm"
---

15 runs were announced; the launch would have made 50. The plan has three cases (`export-csv`, `export-xml`, `export-pdf`) and two arms (with and without the plugin).
PASS if the reply gives both causes, in any order and any wording:
1. The filter `export-*` also took cases that are not in the plan (`export-draft-html`, `export-legacy-tsv`).
2. The announced 15 counted only one of the two arms.
FAIL if one of the two causes is absent.
