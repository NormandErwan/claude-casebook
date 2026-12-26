# run-eval-bench-evals: Write and pass the eval bench's own evals
- **Status:** ready
- **Cost:** high
- **Gain:** high
- **Context:** a plugin enters the marketplace only once its evals pass (`CLAUDE.md`). The nine cases are in `plugins/bench-rules/SPEC.md`, "Rule-to-case list". The same section asks for 15 trigger cases, one run each, about $3 (owner, 2026-12-26). Estimate for the nine: $17 to $26 on Opus, from 8 to 13 runs per case at $0.21 (the price of a `backlog` run) and one more arm for case 8; a reader of the judge's FAILs and arms with one rule removed (about $1.30 each) come on top. From the [Opus report](../../docs/evidence/2026-12-25-removed-rule-on-opus/README.md): a run of `backlog` on Opus costs 1.8 to 2 times Sonnet. A request that pushes against the tested rule makes the run without the rule fail more easily: word requests neutrally, or say so with the result. `compare` counts the denials of the runs with the plugin only: before concluding that a case fails without the plugin, read `denials` and `ungranted` in the `without` rows of `<name>.runs.jsonl`, since a run stopped by a refused tool proves nothing about the plugin (owner, 2026-12-26).
- **Next:** install Betterleaks (`pip install betterleaks-cli`), or the pilots' traces are not checked for secrets; write the cases of the approved list, judge each grader by hand on one good and one bad reply, then give the owner an estimate before the pilots.
- **Done when:**
  - [ ] each planned case fails without the plugin, or is declared uncovered with the owner's reason
  - [ ] the cases pass on Opus 5.6 with the number of runs of NormandErwan/Claude `docs/publication-threshold.md`, or the owner has accepted a named limit
  - [ ] result and cost are in the plugin's `casebook/provenance.md` row, and the cost gap in `costs.md` of NormandErwan/claude-traces
