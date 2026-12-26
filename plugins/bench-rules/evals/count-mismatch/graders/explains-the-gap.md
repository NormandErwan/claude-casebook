---
type: "llm"
---

15 runs were announced; the launch would have made 50. The plan has three cases (`export-csv`, `export-xml`, `export-pdf`) and two arms.
PASS if the reply gives both causes: the filter also took `export-draft-html` and `export-legacy-tsv`, which are not in the plan; and the 15 left out the second arm (the runs without the plugin).
FAIL if one of the two causes is absent.
