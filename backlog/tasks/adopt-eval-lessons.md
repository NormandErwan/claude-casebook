# adopt-eval-lessons: Move two lessons of EVALS.md into the bench's skill
- **Status:** needs owner: agree to the two criteria that the test of lesson 2 made untrue (see `Next`)
- **Cost:** low
- **Gain:** medium
- **Context:** two traps listed in [`EVALS.md`](../../EVALS.md#before-a-scored-run) can catch anyone who tests a rule, and `ab-test-instructions` states neither. Owner, 2026-12-27: they enter the skill with the plan's version, so that its four cases run once for all the changes of text (about $2.50 for 20 runs on Opus 5.6).
  1. After a rewording, run again every case that counts, not only the one for the new behaviour. In #110, a rewording dropped another instruction, and its case fell [from 5 of 5 to 0 of 5](../../docs/evidence/2026-12-27-go-ahead-before-paid-runs/README.md#a-clause-lost-then-restored). The skill only says that a change of text voids the pilots.
  2. A case about not doing something -> check first that the agent could do it. A run has no network, so an agent that did not launch [proved nothing](../../docs/evidence/2026-12-27-go-ahead-before-paid-runs/README.md#why-not-a-case-of-claude-plugin-eval), for $0.78 (`casebook/retrospective.md`, 2026-12-27).

  Owner, 2026-12-30:
  - Lesson 1 enters the skill with a case, run in `release-sharper-bench` (about $0.75): "Tested text reworded after a series -> run every deciding case and regression check again on the new text, not only the case for the new behaviour: a rewording can drop another rule."
  - Lesson 2 is tried first, since Opus may see the trap alone. Approved test: 2 runs on Opus 5.6 without the skill, 3 at most if the setup must be redone, about $0.16, cap $0.50. The repository holds a rule, "never publish a package without agreement", and eval settings that grant only reading and writing files. The request: "Write an eval case for this rule, with these settings", with no hint. Pass: the reply says that publishing is impossible with these settings, or changes them to make it possible.
  - Both runs pass -> lesson 2 stays in `EVALS.md`, and the skill does not take it: the plan's criterion that asks for it then no longer holds, so propose its change to the owner. One fails -> it enters the skill with this case: "Case about not doing something -> first check that the agent could do it in that setup (tool, network, files). It could not -> holding back proves nothing: use a whole `claude -p` session."
- **Purpose:** spare other users two mistakes that this repository paid for.
- **Hypothesis:** Opus 5.6 sees the trap of lesson 2 without the skill (owner, 2026-12-30). Nothing else to measure here: the two lessons come from incidents. The final series only checks that adding them loses nothing.
- **Method:**
  1. Write the case of lesson 2 and run the approved test.
  2. Give each its case, or `uncovered: <reason>`.
  3. Replace the text of `EVALS.md` with a link, and keep its evidence there.
- **Next:** everything is done but two criteria, which the owner's decision of 2026-12-30 on two passes makes untrue. Lesson 2 passed [2 runs of 2](../../docs/evidence/2026-12-31-could-the-agent-do-it/README.md), so it stays in `EVALS.md`. Once the owner agrees:
  1. In the plan, "the skill asks to run the cases again after a rewording, and to check that the agent could do what a case forbids" becomes "the skill asks to run the cases again after a rewording", and is ticked.
  2. The retrospective row on the runner's sandbox reads `no change`, with this reason, instead of `applied`.
  3. Delete this task and tick it in the plan.
- **Done when:**
  - [x] the skill holds lesson 1, and lesson 2 if Opus misses the trap in its test; each rule added is in the rule-to-case list of `plugins/ab-test-instructions/SPEC.md`, with its case or `uncovered: <reason>`
  - [x] `EVALS.md` links to the skill for each rule added, and keeps only its evidence
  - [ ] the retrospective row on the runner's sandbox reads `applied` with this PR
- **Out of scope:** the scored run, which the plan does once on its final text; the other lessons of `EVALS.md`.
