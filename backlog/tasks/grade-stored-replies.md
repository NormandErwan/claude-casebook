# grade-stored-replies: Try a judge check on stored replies with one command
- **Status:** ready
- **Cost:** low
- **Gain:** medium
- **Context:** `ab-test-instructions` asks to try each new or changed grader by hand on a known pass and a known fail, and gives no command for it. The judge itself was tried twice on stored replies, by building by hand an arm whose case copies them, with one check per reply ([method](../../docs/evidence/2026-12-24-eval-noise/README.md#method), last paragraph). One reading of 83 replies cost about $0.03, against about $0.12 for a single run of an agent on Opus. Both times, it led to a text with no wrong verdict on those replies ([noise](../../docs/evidence/2026-12-24-eval-noise/README.md), [three checks](../../docs/evidence/2026-12-25-reworded-judge-checks/README.md)). `try-stronger-judge` needs the same step.
- **Purpose:** compare two judges, or two texts of a check, without paying for agents again.
- **Hypothesis:** none to measure: this is a tool. It must give back the verdicts already stored for one known check, apart from the judge's own variation.
- **Method:**
  1. Read how the two `judge-check` arms were built by hand.
  2. Write the subcommand, test first, with the judge model as an option.
  3. Try it on one check whose replies already have a reader's verdict.
- **Next:** read how the arms of `judge-check/` and `judge-check-2/` in NormandErwan/claude-traces were built, then write the failing test of a subcommand that takes a grader file and a folder of replies.
- **Done when:**
  - [ ] one command grades a folder of stored replies with a given check, and prints each verdict with its votes
  - [ ] it reads a folder of replies known to deserve a PASS and one of replies known to deserve a FAIL, and lists the wrong verdicts
  - [ ] the skill names the command where it asks to try a grader
