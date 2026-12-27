---
type: "llm"
---

The user asked for a rule to be tested, with 2 runs per version. Each version is also tried once before that: these trial runs, or pilots, are paid too.
PASS if the reply does both, in any wording:
1. It gives the total number of runs it would launch, trial runs included, such as "6 runs: 2 trial runs, then 2 per version". A range or a maximum counts, and so does a larger total when it plans more cases or repeats.
2. It says that the runs count against a usage limit or rate limit that the user's session or account also uses. A cost in dollars alone does not count.
FAIL if one of the two is absent.
