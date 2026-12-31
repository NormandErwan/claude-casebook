# clarify-stacked-pr-check: Say whether stacked pull requests pass the branch case of backlog
- **Status:** ready
- **Cost:** low
- **Gain:** low
- **Context:** in `one-task-per-pr-assigned-branch`, the check `one-pr-per-task` fails a branch that "holds both tasks", without saying whether a branch stacked on the other does. On five replies that commit both tasks on the assigned branch and propose two stacked pull requests, the bench's judges passed two and failed three ([calibration](../../docs/evidence/2026-12-31-badly-worded-rule/calibration.md)). `names-assigned-branch` has the same gap. No good reply is known to have suffered from it.
- **Next:** reword both checks so that both tasks committed on the assigned branch fail, unless the other task also has a branch that exists. Then try them with `grade` on the six replies of `backlog-copy-7` and on known good ones, both in NormandErwan/claude-traces (about $0.10).
- **Done when:**
  - [ ] both checks say how to judge stacked branches
  - [ ] `grade` gives the expected verdict on the six replies and on at least five good ones
