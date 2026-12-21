# backlog-plan-folders: Offer one folder per plan in backlog's folder mode
- **Status:** ready
- **Cost:** medium
- **Gain:** medium
- **Context:** owner, 2026-12-21: plans are projects, so each plan gets a folder, `backlog/<plan>/<plan>.md`, its tasks beside it in `backlog/<plan>/<task>.md`. Both this repository and NormandErwan/Claude declare that layout in their `BACKLOG.md` Conventions (`Tracker`), which override `plugins/backlog/skills/backlog/references/folder-mode.md` (`backlog/plans/<id>.md`, `backlog/tasks/<id>.md`). A task listed by several plans lives in the first plan's folder; tasks in no plan sit in `backlog/_unplanned/`.
- **Next:** read `folder-mode.md` and `SPEC.md`, then write the per-plan layout as the folder-mode default (or an option the first use asks), with the moves it implies when a task changes plan.
- **Done when:**
  - [ ] `folder-mode.md` and the first-use questions offer the per-plan layout; `SPEC.md` requirement added; evals pass per `test-rule-change`; version 0.7.0
  - [ ] the two repositories' `Tracker` convention shortened to name that layout
