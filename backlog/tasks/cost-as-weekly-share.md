# cost-as-weekly-share: Calibrate the Cost levels as a share of the weekly limit
- **Status:** blocked: waits for five finished tasks with a `Spent` entry, in this repository or NormandErwan/Claude
- **Cost:** low
- **Gain:** medium
- **Context:** owner, 2026-12-21: keep `Cost` in dollars for now; calibrating it as a share of the weekly usage limit is worth a later task. The binding limit is the weekly one, of unknown size, 75 % of it for the two repositories (`BACKLOG.md` `Objectives`). Each finished task records `Spent` with the weekly gauge the owner reports, so the share per Cost level can be read from data rather than converted from tokens, which the 5-hour gauge's rounding and the unknown cache weight made unreliable (owner measurement, 2026-11-24).
- **Next:** list the `Spent` entries, group them by their `Cost` level, give the range of `% weekly` per level.
- **Done when:**
  - [ ] the owner keeps or redefines the Cost levels from that table, in the `Extra fields` convention of both repositories
