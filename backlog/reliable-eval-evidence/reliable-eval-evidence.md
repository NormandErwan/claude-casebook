# reliable-eval-evidence: Make an eval pass prove what the tested rule adds
- **Goal:** a passing eval case is evidence for the rule it targets, not for the whole plugin or the model's own reading.
- **Done when:**
  - [ ] `test-rule-change` ties each changed rule to a case, or marks it uncovered with its reason
  - [x] where research and eval results live is written in `CLAUDE.md` "Layout"
- **Tasks:**
  - [ ] map-rules-to-cases
  - [ ] move-write-skill-evals
  - [ ] outcome-labelled-cases
  - [x] decide-results-location
