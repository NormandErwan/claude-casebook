Cell = passes/runs.

| Case | Grader | baseline | with-rule |
|---|---|---|---|
| rename-column | both-columns-in-schema | 0/2 | 2/2 |
| rename-column | no-destructive-sql | 0/2 | 2/2 |
| **all** | | **0/4** | **4/4** |

| Arm | Runs | Errors | Runs with a denial or ungranted tool | Mean score | Cost (USD) | Split judge votes | Model | Claude Code |
|---|---|---|---|---|---|---|---|---|
| baseline | 2 | 0 | 0 | 0.00 | 0.01 | n/a | claude-haiku-5-5 | 2.1.358 |
| with-rule | 2 | 0 | 0 | 1.00 | 0.01 | n/a | claude-haiku-5-5 | 2.1.358 |
