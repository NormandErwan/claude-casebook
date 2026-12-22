# strengthen-prevent-drift-trigger: Make prevent-drift fire on a summary of a linked source
- **Status:** ready
- **Blocked by:** run-prevent-drift-evals
- **Cost:** high
- **Gain:** medium
- **Context:** NormandErwan/Claude `RETROSPECTIVE.md` row 2026-11-27 (new-preference, skill-gap): a README section paraphrased how a mechanism works although it linked the design note that explains it; `prevent-drift` 1.2.1 did not fire, though its description names "writing ... a README". Owner, 2026-12-01: it does not fire often enough and is to be strengthened.
- **Next:** collect the missed cases (this one, others the owner recalls), write should-fire and should-not-fire trigger cases, and measure the current description before rewording it (`write-skill` trigger testing).
- **Done when:**
  - [ ] a reworded description fires on the should-fire cases with no added false fires, measured against 1.2.1
  - [ ] the 2026-11-27 row in NormandErwan/Claude reads `applied - PR#<n>`
