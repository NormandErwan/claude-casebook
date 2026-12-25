# casebook-spec: Write the casebook plugin's spec
- **Status:** ready
- **Blocked by:** extract-eval-bench-plugin
- **Cost:** low
- **Gain:** high
- **Context:** owner, 2026-12-21: one plan per skill, starting from its spec, as `backlog` 0.5 and 0.6 were built. `plugins/casebook/` has no `SPEC.md`; `CLAUDE.md` "Layout" gives its template (`spec-driven-development` plus Assumptions, Requirements, Known incidents). Its incidents are in `casebook/retrospective.md` and `casebook/provenance.md`. The requirements can carry their eval case or `uncovered: <reason>` from the start (`test-rule-change`, "Rule-to-case list").
- **Next:** draft `plugins/casebook/SPEC.md` from `METHOD.md`, the plugin's skills and its ledger rows, then list the requirements no task covers.
- **Done when:**
  - [ ] `plugins/casebook/SPEC.md` written and reviewed by the owner
  - [ ] each open requirement is covered by a task in `ship-casebook`
