# release-sharper-bench: Release the next version of the bench
- **Status:** ready
- **Blocked by:** detect-badly-worded-rule, check-runs-independent, compare-real-claude-md, outcome-labelled-cases
- **Cost:** high
- **Gain:** high
- **Context:** any change of text voids the pilots, so the four cases that fail without the plugin (R1, R2, R5, R6) run once, on the final text. The measures of the plan may change that text: they come first.
- **Purpose:** people who install the bench get the version that the plan's measures support.
- **Hypothesis:** the four cases still pass on the final text: 5 of 5, or 4 of 5 then at least 4 of 5 more. This checks that nothing was lost. It does not measure a gain over 0.15.0.
- **Method:**
  1. Shorten the text, then have a fresh reader compare it with the rule list of `SPEC.md`.
  2. Run one whole session with the plugin alone ([`EVALS.md`](../../EVALS.md#before-a-scored-run), step 4), about $0.80.
  3. Run the four cases, 5 runs each, on Opus 5.6, about $2.50, judged by Haiku, then by Sonnet on its FAILs and on every verdict of the deciding checks. The case of R6 (`judge-fail-read`) checks the rule that this judge changed: look at it first. Add every case that the plan created, its baseline first (about $0.75 each): `go-ahead-rule` (R3.14), whose baseline already failed ([report](../../docs/evidence/2026-12-31-could-the-agent-do-it/README.md)); count $0.25 to $0.30 a run, and check in its pilot that the skill loads, since its request only asks to write a case. Then `reworded-after-series` (R3.13), whose check `reruns-older-cases` must first be tried with `grade` on replies known to pass and to fail. If its baseline passes twice, it leaves the series and becomes a regression check, R3.13 `uncovered` in `SPEC.md`. Add the 15 trigger cases ($1.40) only if the description changed.
  4. Update the study, the provenance row, the version and `CHANGELOG.md`, then open the plan's PR to `main`.
- **Next:** check that every other task of the plan is ticked, then start the review of the text.
- **Done when:**
  - [ ] the four cases and those the plan created pass on the final text, with the cost in the `casebook/provenance.md` row
  - [ ] the study holds the results of the plan's measures, whatever they are
  - [ ] the version is merged to `main` and tagged by CI
