# session-before-series: Decide whether the bench asks for a whole session before a series
- **Status:** blocked: waits for the next two skills evaluated in the order of `EVALS.md`
- **Cost:** low
- **Gain:** medium
- **Context:** for 0.15.0, one whole session with the plugin alone showed a fault that no eval case had shown, after the paid series had passed ([report](../../docs/evidence/2026-12-27-bench-rules-standalone/README.md)). [`EVALS.md`](../../EVALS.md#before-a-scored-run) now puts that session before the series. This is a deduction from one skill, so it is not in `ab-test-instructions`, which other people install.
- **Next:** for each of the two skills, read what the session showed that the cases did not, and its cost.
- **Done when:**
  - [ ] the owner has decided, on the two observations, whether the step enters `ab-test-instructions`, stays in `EVALS.md` or is dropped
