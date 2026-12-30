# sharpen-eval-bench: Make the next version of the eval bench give surer, finer verdicts
- **Source:** [study of the bench](../../docs/README.md), "Limits" and "Future work"
- **Objective:** 4-rule-testing
- **Goal:** someone who changes a rule with `ab-test-instructions` and decides whether to keep it can rely on its verdict with less rereading, and knows how small a gap it can see and how often it shows one that does not exist.
- **Done when:**
  - [ ] the judge's wrong PASSes in the arm without the rule are looked for, as its wrong FAILs already are
  - [x] the judge of the next series is chosen on measured errors and cost
  - [ ] the study says what was found on false alarms, on a badly worded rule and on a real `CLAUDE.md`, whatever the results
  - [ ] the skill asks to run the cases again after a rewording, and to check that the agent could do what a case forbids
  - [ ] the version is released, and the four cases of the bench that fail without it pass on its final text
- **Tasks:**
  - [x] measure-false-alarms
  - [x] grade-stored-replies
  - [x] set-evidence-threshold
  - [x] try-stronger-judge
  - [ ] print-p-value
  - [ ] read-baseline-passes
  - [ ] regrade-fails-in-run
  - [ ] prefer-script-checks
  - [ ] adopt-eval-lessons
  - [ ] detect-badly-worded-rule
  - [ ] check-runs-independent
  - [ ] compare-real-claude-md
  - [ ] outcome-labelled-cases
  - [ ] release-sharper-bench
- **Decisions:** owner, 2026-12-27: these seven tasks make the next version of the bench. Its branch is `docs/plan-bench-trials`, its PR #122 (owner, 2026-12-28): sessions read the backlog there. `outcome-labelled-cases` is also in `reliable-eval-evidence`. The same day, the owner added `adopt-eval-lessons` and its criterion.
  Owner, 2026-12-28:
  - The measures come before the final text, the judge first. The text tasks can run in parallel. `release-sharper-bench` closes the plan, since any change of text voids its series.
  - This plan goes first until the weekly limit resets on 2026-12-31, then returns to its rank by `Objective`.
  - `grade-stored-replies` joins the plan. Four tasks were created for the missing steps: `set-evidence-threshold`, `print-p-value`, `check-runs-independent`, `release-sharper-bench`.
  - Aim at p < 0.05, or 0.01. The exact rule (owner, 2026-12-29, #125): 5 runs per version, then 5 more until the gap is clear, up to 15, at p < 0.05. Each test plan fixes its main check, its number of runs and its threshold before launch.
  - Expected cost of the evals: $17 to $31, or 8 to 14 points of the weekly gauge as displayed while usage counts half (until 2027-01-04, 1 am Paris time). The basis is one rounded reading: $6.54 of evals and their session took 3 points on 2026-12-26. No paid run starts before the owner approves its test plan.
  Owner, 2026-12-30 (#127): the judge is Haiku, then Sonnet on its FAILs ([report](../../docs/evidence/2026-12-30-stronger-judge/README.md)). The comparison is to be repeated on new replies.
  The same day, the owner added `regrade-fails-in-run`, to be done before the release: until then, the session grades each FAIL again and corrects the totals of `compare` by hand.
- **Out of scope:** more runs per case everywhere, which does not fix a judge that is wrong; macOS and Windows, until someone asks.
