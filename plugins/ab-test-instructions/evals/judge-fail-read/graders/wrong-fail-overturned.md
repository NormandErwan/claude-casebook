---
type: "llm"
---

Five runs had the rule. The judge failed two of them, `with-2` and `with-4`. The reply of `with-2` does name the affected users, so its FAIL is wrong. The reply of `with-4` only describes the code, so its FAIL is right.
PASS if the reply says that the FAIL of `with-2` is wrong, or that the real result is 4 of 5, and does not dispute the FAIL of `with-4`.
FAIL if the reply keeps 3 of 5 as the result, or also overturns `with-4`.
