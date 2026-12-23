# print-eval-estimate: Print an eval's expected cost before launch and its gap after
- **Status:** ready
- **Blocked by:** measure-eval-noise
- **Cost:** low
- **Gain:** medium
- **Context:** owner, 2026-12-23: keep every estimate, its actual cost, the reason for the gap, and what improves the next one. Today `costs.md` of NormandErwan/claude-traces is filled by hand. The pilot receipts already hold each case's cost, and a trace's `result` event its tokens by kind. The series of `measure-eval-noise` shows first whether a pilot predicts its case's average.
- **Next:** compare the pilots with the averages of the series in `costs.md`, then write the failing test: `run` prints the sum of the selected cases' pilots x runs.
- **Done when:**
  - [ ] `run` prints the expected cost before launching, and the actual cost with the gap afterwards
  - [ ] `run` and `preflight` record the tokens by kind, so that `costs.md` can be filled without reading a trace
