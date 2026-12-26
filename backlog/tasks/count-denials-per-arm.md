# count-denials-per-arm: Count only the shown arm's denials in the comparison
- **Status:** ready
- **Cost:** low
- **Gain:** low
- **Context:** with `--ablation with-without`, the last table of `bench-rules.py compare` counts the runs with a denial over both arms, `with` and `without`, while its `Runs` column counts the `with` arm alone. Seen on 2026-12-26 on a made-up result: 1 run, 2 runs with a denial. Results run with `--ablation none`, the default of `run`, are right. A change to the script invalidates the pilots already paid, so do it before the pilots of `run-eval-bench-evals`, or after its series.
- **Next:** write the failing test: `compare` on two `with-without` results whose `without` runs alone have a denial shows 0.
- **Done when:**
  - [ ] the count of runs with a denial or an ungranted tool covers the same runs as the `Runs` column
