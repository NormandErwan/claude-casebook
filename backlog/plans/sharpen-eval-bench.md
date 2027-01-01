# sharpen-eval-bench: Make the next version of the eval bench give surer, finer verdicts
- **Source:** [study of the bench](../../docs/README.md), "Limits" and "Future work"
- **Objective:** 4-rule-testing
- **Goal:** someone who changes a rule with `ab-test-instructions` and decides whether to keep it can rely on its verdict with less rereading, and knows how small a gap it can see and how often it shows one that does not exist.
- **Done when:**
  - [x] the judge's wrong PASSes in the arm without the rule are looked for, as its wrong FAILs already are
  - [x] the judge of the next series is chosen on measured errors and cost
  - [x] the study says what was found on false alarms, on a badly worded rule and on a real `CLAUDE.md`, whatever the results
  - [x] the skill asks to run the cases again after a rewording, and to check that the agent could do what a case forbids
  - [x] the skill names the setup to use for each situation (`claude plugin eval`, `claude -p`, a real session), what it cannot show, its evidence or "not tested", and how to check before the series that the tested text reached the agent
  - [ ] the version is released, and the four cases of the bench that fail without it pass on its final text
- **Tasks:**
  - [x] measure-false-alarms
  - [x] grade-stored-replies
  - [x] set-evidence-threshold
  - [x] try-stronger-judge
  - [x] regrade-fails-in-run
  - [x] read-baseline-passes
  - [x] print-p-value
  - [x] adopt-eval-lessons
  - [x] detect-badly-worded-rule
  - [x] check-runs-independent
  - [x] compare-real-claude-md
  - [x] choose-runner-by-situation
  - [x] compare-vague-rule-claude-md
  - [ ] outcome-labelled-cases
  - [ ] audit-bench-dependencies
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
  Owner, 2026-12-30, on the five tasks from `regrade-fails-in-run` to `adopt-eval-lessons`:
  - They are done in the order of the list, one PR after the other: all five change the skill or its script.
  - The procedure of #125 is replaced: 5 runs per version, stop only if p < 0.01, else 10 more, and conclude on the 15 at p < 0.05. The reasons are in the [report](../../docs/evidence/2026-12-29-evidence-threshold/README.md#the-rule-to-choose).
  - Only the deciding checks get a p-value. A deciding check observes directly what the changed rule asks for: one per rule, named in the test plan before the first run. The others show that a run is valid, explain a failure, or point to harm to test.
  - Sonnet reads every verdict of a deciding check, in both versions (`read-baseline-passes`).
  Owner, 2026-12-31: no rule on preferring a check by script to the judge. On 150 stored verdicts, Haiku then Sonnet made no mistake, so the rule would have corrected nothing ([report](../../docs/evidence/2026-12-31-trace-checks/README.md)). To reopen if Sonnet is wrong on an action that the files show.
  Owner, 2027-01-01: `choose-runner-by-situation` joins the plan, with its criterion. What matters most is to compare the two setups, then to say when to use which. It comes before `release-sharper-bench`, since it changes the text of the skill. The same day: stay on `plugin eval`, put the `CLAUDE.md` in the request, and build no runner around `claude -p` (#139).
  The same day, `compare-vague-rule-claude-md` joins the plan (#137). It serves the criterion on a real `CLAUDE.md`: check that the bench, which now writes the text in the request itself, brings no bias compared with `claude -p`.
  The same day, `audit-bench-dependencies` joins the plan, just before the release. The owner also chose to correct the bench, rather than to go back to its hook or to write the limit (#137). The audit serves the goal, a verdict that can be relied on, and no criterion of its own.
- **Out of scope:** more runs per case everywhere, which does not fix a judge that is wrong; macOS and Windows, until someone asks.
