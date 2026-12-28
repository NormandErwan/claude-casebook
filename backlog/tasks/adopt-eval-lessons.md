# adopt-eval-lessons: Move two lessons of EVALS.md into the bench's skill
- **Status:** ready
- **Cost:** low
- **Gain:** medium
- **Context:** two traps listed in [`EVALS.md`](../../EVALS.md#before-a-scored-run) can catch anyone who tests a rule, and `ab-test-instructions` states neither. Owner, 2026-12-27: they enter the skill with the plan's version, so that its four cases run once for all the changes of text (about $2.50 for 20 runs on Opus 5.6).
  1. After a rewording, run again every case that counts, not only the one for the new behaviour. In #110, a rewording dropped another instruction, and its case fell [from 5 of 5 to 0 of 5](../../docs/evidence/2026-12-27-go-ahead-before-paid-runs/README.md#a-clause-lost-then-restored). The skill only says that a change of text voids the pilots.
  2. A case about not doing something -> check first that the agent could do it. A run has no network, so an agent that did not launch [proved nothing](../../docs/evidence/2026-12-27-go-ahead-before-paid-runs/README.md#why-not-a-case-of-claude-plugin-eval), for $0.78 (`casebook/retrospective.md`, 2026-12-27).
- **Purpose:** spare other users two mistakes that this repository paid for.
- **Hypothesis:** none to measure here: the two lessons come from incidents. The final series only checks that adding them loses nothing.
- **Method:**
  1. Draft one line per lesson, and show them to the owner.
  2. Give each its case, or `uncovered: <reason>`.
  3. Replace the text of `EVALS.md` with a link, and keep its evidence there.
- **Next:** draft one line for each: the first in "A/B test plan", the second in "Rule-to-case list". Show them to the owner.
- **Done when:**
  - [ ] the skill holds both rules, and each is in the rule-to-case list of `plugins/ab-test-instructions/SPEC.md`, with its case or `uncovered: <reason>`
  - [ ] `EVALS.md` links to the skill for both, and keeps only their evidence
  - [ ] the retrospective row on the runner's sandbox reads `applied` with this PR
- **Out of scope:** the scored run, which the plan does once on its final text; the other lessons of `EVALS.md`.
