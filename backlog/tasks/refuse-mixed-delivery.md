# refuse-mixed-delivery: Refuse to compare results that gave the CLAUDE.md in two ways
- **Status:** ready
- **Cost:** low
- **Gain:** low
- **Context:** found in the review of #139. Since that PR, the bench puts the `CLAUDE.md` in the request instead of showing it by a hook, and results of the two kinds are not comparable. Only the `CHANGELOG.md` says so: `check_alike`, called by `compare`, looks at the cases, the graders and `--ablation`. The risk is small, since step 5 of the skill already forbids reusing the runs of an older arm.
- **Next:** have `run` write in each row of `<name>.runs.jsonl` how the text was given, then have `check_alike` read it. An older result has no such field: its arm had a `CLAUDE.md` or not, which its rows do not say.
- **Done when:**
  - [ ] `compare` refuses a result whose rows lack the field beside one whose arm had a `CLAUDE.md`, and names the arm to run again
  - [ ] two older results, or two results of arms without a `CLAUDE.md`, are still compared, each shown by a test
