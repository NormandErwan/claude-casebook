# strengthen-prevent-drift-trigger: Make prevent-drift fire on a summary of a linked source
- **Status:** ready
- **Cost:** high
- **Gain:** medium
- **Context:** NormandErwan/Claude `RETROSPECTIVE.md` row 2026-11-27 (new-preference, skill-gap): a README section paraphrased how a mechanism works although it linked the design note that explains it; `prevent-drift` 1.2.1 did not fire, though its description names "writing ... a README". Owner, 2026-12-01: it does not fire often enough and is to be strengthened. [exploration of 2026-12-23](../../docs/evidence/2026-12-23-map-rules-to-cases/README.md): on the two eval prompts, Sonnet 5.5 called the skill in 1 of 6 runs (`restate-config` 1 of 4, `drifted-copies` 0 of 2); once loaded, `restate-config` passed 3/3 against 0/3 without the plugin. Owner, 2026-12-23: this task goes before `run-prevent-drift-evals`, since a scored run of a skill that rarely loads says little about its text.
- **Next:** collect the missed cases (this one, the two eval prompts, others the owner recalls), write should-fire and should-not-fire trigger cases, and, once `compare-eval-real-sessions` is done, measure the current description before rewording it (`write-skill` trigger testing).
- **Done when:**
  - [ ] a reworded description fires on the should-fire cases with no added false fires, measured against 1.2.1
  - [ ] the 2026-11-27 row in NormandErwan/Claude reads `applied - PR#<n>`
