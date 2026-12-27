# casebook-spec: Write the casebook plugin's spec
- **Status:** ready
- **Cost:** low
- **Gain:** high
- **Context:** owner, 2026-12-21: one plan per skill, starting from its spec, as `backlog` 0.5 and 0.6 were built. `plugins/casebook/` has no `SPEC.md`; `CONTRIBUTING.md` "Writing a plugin's spec" gives its template and the example. Its incidents are in `casebook/retrospective.md` and `casebook/provenance.md`. The requirements can carry their eval case or `uncovered: <reason>` from the start (`ab-test-instructions`, "Rule-to-case list"). The spec also prepares the evals: read [`EVALS.md`](../../EVALS.md#before-a-scored-run) "Before a scored run" first.
- **Next:** draft `plugins/casebook/SPEC.md` from `METHOD.md`, the plugin's skills and its ledger rows, then list the requirements no task covers.
- **Done when:**
  - [ ] `plugins/casebook/SPEC.md` written and reviewed by the owner
  - [ ] each open requirement is covered by a task in `ship-casebook`
