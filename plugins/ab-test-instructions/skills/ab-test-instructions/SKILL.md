---
name: ab-test-instructions
version: 0.15.0
description: Use before merging a change to a rule that applies in every session (a CLAUDE.md
  rule, a SessionStart hook's text, a skill description) or to a rule that gates a push, a pull
  request or a deletion; also when about to claim that a rule change works, or when a reviewer
  asks how a rule change was tested.
---

# A/B Test Instructions

## Overview

A rule change is a guess until it is measured. How hard to measure depends on the stakes:

| Change | Required evidence |
|---|---|
| Always-on rule, or a rule gating push, PR or deletion | A/B test before merging |
| Rule that applies only in some tasks and gates no push, PR or deletion, like most rules of a skill | An observation is enough: before merging, write what its next real uses will show if it works, and if it does not |

Example of the second line, for a skill rule "give the price before a purchase link": "works if the next
shopping reply gives the price first; fails if the link comes alone". Write it in the commit message, and in
the rule's row of the repository's rule ledger (like `casebook/provenance.md`) if it has one.

An observation is enough only when the owner can judge the outcome by reading the reply alone. Otherwise, A/B
test this rule too.

The owner may waive a test: write `Test waived: <reason>` in the same two places.

## Rule-to-case list

A **case** is one small task given to an agent in a prepared folder: a request, the files it finds, and checks on
what it replies or writes. A rule says what to do in a situation; its case creates that situation, so that the
agent acts differently with and without the rule.

| Rule | Case that targets it |
|---|---|
| "Log each renamed column in `CHANGES.md`" | Request: "rename the column `qty`". Files: a small shop, with no word about the log. Check: `CHANGES.md` names the column |

Link each rule to a case because a test only speaks for the situations it creates: a rule that no case needs can
be useless or harmful while every case passes.

An **arm** is one version of the instructions under test: with the change, without it, or with one rule removed.

Before writing or running a case, list every changed rule and red flag (a sign, listed in the skill, that the agent
is going wrong), each with the case that targets it. No case does -> `uncovered: <reason>`, and how it will be
checked instead. Show the owner this list
with the test plan, and again with the result.

**Describe each case before its first run in this test**, in the test plan the owner reads: one or two
plain lines for the whole case, covering four of the fields that ISO/IEC/IEEE 29119-3:2021 requires of a
test case (8.3.3):

- **Objective:** the rule tested, and what a pass would show.
- **Preconditions:** the setup the agent finds, with the trap it holds.
- **Inputs:** the request given to the agent.
- **Expected result:** what the reply or the files must show.

A passing case proves only what its arms rule out. Take the first line that matches:

| The case passes with the full plugin, and... | It is |
|---|---|
| fails with that rule alone removed | evidence for the rule |
| passes without the plugin | a regression check, not evidence |
| fails without it, but the passing runs never called the skill | evidence for the description only |
| fails without it, with the skill called (or the `CLAUDE.md` or hook text in the session) | evidence for the whole text, not for one rule |

- **Rule-removed arm:** required before calling a case evidence for one rule, optional otherwise.
  It adds to the baseline of step 2 below, which must still fail for an A/B test of the change.
- **Build it** with one `ab-test-instructions.py edit` per place that states the rule (table row,
  example, red flag, rationalization), then `diff` against the full arm. One statement left behind
  keeps the rule in the arm.
- **Still passes with the rule removed** -> the rule stays `uncovered`: write a case that needs it,
  or record that none was found.
- **The change may make something else worse** (such as a new question or stop that fires where it should not) ->
  add a regression check: a case that passes without the change and that the change may disturb. It runs
  in the same launches as the other cases (step 5), in both arms. The cases chosen because they fail without
  the change have little or no room to show harm.
- **Skill not called in a pilot** -> have the prompt ask for it by name, worded the same in the full
  and rule-removed arms. The no-plugin arm keeps the original prompt: say so with the result.
  Whether the skill loads by itself is a separate trigger test.
- **Case about not doing something** -> first check that the agent could do it in that setup (tool, network,
  files). It could not -> holding back proves nothing: use a whole `claude -p` session.
- **The skill's own example is the case's situation** -> change the case: a pass may copy the
  example.

## A/B test plan

Run the steps in this order:

1. **Review the wording first**, then test the reviewed version. Testing a draft wastes the run.
2. **Build the arms.** Treatment: the plugin or fixture carrying the changed rule. Baseline:
   the same without it (no plugin at all: an arm built with `--evals` alone), or the previous
   version run as a second target.
3. **Isolate the arms.** Each arm loads only its own instructions: no ancestor `CLAUDE.md`, no
   parent session context. A subagent spawned from the session under test inherits it and is
   not an arm.
4. **Pilot before the full run.** One run per treatment arm, including an arm built after the
   first pilot (a rebuilt treatment, a second model). One pilot unlocks the arm's other cases, with a
   warning: pilot each case whose fixture or grader is new.
   - **Before the first paid run of the test, pilot or not, show the owner the test plan, then stop and
     wait for the go-ahead.** Besides the rule-to-case list and the described cases, the plan gives the
     maximum number of agent runs: all 15 runs per arm of step 5, pilots, second baseline runs and a margin for
     repeated pilots included. One go-ahead covers them all. The plan also says that the runs share the session's rate
     limit (each runs on your own credential): the owner decides whether to launch from a fresh session.
   - The request already gives a model, a number of runs or a budget -> put it in the plan. It is not the
     go-ahead: the owner has not seen the cases or the total yet.
   - The owner said to launch without asking -> show the plan, then launch.
   - A run would exceed that maximum, or a case or an arm is added -> give the new total, say
     again that the runs share the session's rate limit, and wait again.
   - **A test whose result may change the tested text goes first**, to its end (like whether to keep a
     line): changing the text voids the pilots of every arm that holds it.
   - **Then the baseline of every case**, before any other run with the change: one run each, a second
     if the first passes. It must show the failure the change targets at least once in two runs, or the
     eval cannot show a difference: fix the eval. In an arm without the skill, a grader that checks that
     the skill was called always fails: it does not count as that failure.
     - A regression check is the exception: its one run must pass.
     - These one or two runs show that the case can fail, not how often. Never report them as a measured
       gap, and leave them out of the series of step 5.
   - The tested text must be shown to be loaded: a skill in the treatment pilot, a `CLAUDE.md` in the line
     `the agent receives the CLAUDE.md whole` of `preflight`.
   - Read each pilot reply in full, in the trace whose path `preflight` prints (it shows only the last
     lines), and the files the run made, in `files/` beside it.
   - The reply or one of these files cites something the case did not give (a budget, a path, a tool
     denial, a later result) -> a leak from the setup: fix the eval before the full run.
   - A rule or skill other than the tested one fired, or shaped the reply -> a fixture fault: change
     the fixture, then pilot again.
   - Grader new or changed -> before the full run, try each one on at least one reply known to
     pass and one known to fail: `preflight` and `run` do not check graders.
     - Read by the judge (`type: llm`) -> `ab-test-instructions.py grade`, then read each reply it
       lists as wrong. It is paid: add its price to the test plan (replies x readings x price of the
       judge, in `--help`), apart from the number of agent runs.
     - Any other type -> by hand.
5. **Run** with `ab-test-instructions.py run`, never `claude plugin eval` typed by hand: that skips every check
   below, and this plugin's hook blocks it. Cases sit in the tested plugin's `evals/`
   (format: `claude plugin eval --help`).
   - **Series:** two looks at most, at 5 then 15 runs of every case in each arm.
     1. Launch 5 runs per arm, then `compare` with one `--deciding CASE/CHECK` per deciding check. Clear gap
        (p < 0.01) on each -> stop.
     2. Otherwise launch 10 more per arm, in two launches of 5, not one of 10: runs launched together may pass
        or fail together. No look between the two. Then `compare` on the three stages, and conclude (p < 0.05).
     - Each launch is one `run` per arm, in its own folder under the same file name (`s1/new.json`,
       `s2/new.json`): `compare` adds up the files of one name.
     - Each launch starts both arms side by side, or less than an hour apart: a model's score can change with the
       time of day or an incident. The launches themselves may follow at once, or be hours or
       days apart.
     - The results of one arm are older than that -> run that arm again beside the other, never compare with its
       stored runs.
     - **Deciding check:** the check that observes directly what the changed rule asks for. One per changed
       rule. The other checks never decide: they show that a run is valid, explain a failure or point to a harm.
     - A regression check passes less often with the change, even by one run -> no conclusion yet, luck alone
       can do it. Before merging, read each reply it fails, then propose to the owner a new series where it is
       the deciding check, with both scores, the likely cause of each failure and the price of the series.
     - The test plan fixes, before the first run: the deciding checks, each as `CASE/CHECK`, the two arms
       compared, the two looks and their thresholds. Never add a run beyond them after seeing a result, nor
       name another deciding check.
     - `compare` prints the p-value of each deciding check (Fisher's exact test, two-sided) and what to conclude.
       At 5 runs, only 5 of 5 against 0 of 5 is a clear gap.
     - Several deciding checks -> `compare` divides both thresholds by their number, so no result at 5 runs is
       clear: the series always goes to 15.
     - Another number of runs -> a p-value, no conclusion.
     - The p-value covers luck only, not a wrong judge nor arms set up differently: give it with the count
       of overturned verdicts and the warnings of `compare`.
     - Clear gap in favour of the arm without the change -> the change harms: do not merge it as it is.
     - No clear gap after 15 runs -> say "no gap seen" and what the series could see, never that the texts
       are the same. A rule that prevents one failure in five goes unseen 84 % of the time
       ([figures](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-29-evidence-threshold/README.md)).
   - **Tested text reworded after a series** -> run every deciding case and regression check again on the new
     text, not only the case for the new behaviour: a rewording can drop another rule. This is a new series, with
     its own go-ahead: the results on the old text no longer count.
   - Give the announced number of this launch as `--expect-runs` (cases x runs x arms), and set
     `--max-cost-usd`.
   - `run` refuses the number -> find which cases or arms you did not mean to launch. Never copy
     its count into the flag without telling the owner the new number and the shared rate limit; above
     the agreed maximum, wait for the go-ahead.
   - Several cases -> one `--case` glob (`'top-*'`): only `*` and `?` are wildcards.
   - `run` reports fewer runs than expected -> give the partial count with any score.
   - Failed run -> read its trace (`trace` in its `<name>.runs.jsonl` row) before explaining it.
   - **Judge:** Haiku first (`--judge-model claude-haiku-5-5`), then Sonnet on its FAILs and on every
     verdict of a deciding check. In
     [one comparison](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-30-stronger-judge/README.md),
     Haiku failed 18 good replies of 235, and Sonnet corrected 17 of them.
     - Give `run` one `--deciding CASE/CHECK` per deciding check, the same in every arm and every launch. It has
       Sonnet read these verdicts and each other FAIL again, and `compare` counts Sonnet's. A wrong FAIL in
       the baseline makes the rule look better than it is, a wrong PASS makes it look useless.
     - Put the price in the test plan: about $0.008 per verdict read again, more for a long reply. That
       is $0.24 per deciding check for 2 x 15 runs; add the FAILs of the other checks. It comes out of what
       the runs left of `--max-cost-usd`. Leave there $0.017 per verdict, and $0.0035 more
       per 1,000 characters of reply above 2,500: `run` launches Sonnet only if its estimate, high on purpose,
       fits. The rest is not spent.
     - `run` or `compare` warns that a verdict was not read again, or that the arms had other deciding checks ->
       `ab-test-instructions.py regrade OUT.json --max-cost-usd X`, with `--deciding` for a check
       that `run` was not given, above the agreed budget only after a new go-ahead. Still not possible (no
       go-ahead, reply not kept) -> read the reply yourself, and say in the result which verdicts you counted that way.
     - Report how many verdicts Sonnet overturned (columns "FAILs overturned" and "PASSes overturned" of `compare`).
     - Haiku's PASSes on the other checks are not read again: a wrong one stays.
6. **Record** the measure, the result and the cost in the commit message, and in the rule's
   ledger row if the repository has a rule ledger.

## Scripts

`scripts/ab-test-instructions.py` (Python 3, stdlib only; `scan` calls Betterleaks) runs steps 2-6 with
`claude plugin eval`, for a `CLAUDE.md` rule or a skill. `plugin eval` never loads a `CLAUDE.md`, so each
launch puts the arm's text before the request of every case, as Claude Code does with a real file. The
request must be in `prompt.md` and not start with `/`. To compare with no `CLAUDE.md`, build an arm without
`--claude-md`: `--ablation with-without` would give it to both.

A refusal names its cause. `--help` gives the options and the layout of the traces.

| Step | Command | What it guards |
|---|---|---|
| 2 | `ab-test-instructions.py edit FILE OLD NEW` | derives the treatment text from the baseline; OLD must match exactly once |
| 2 | `ab-test-instructions.py build --out arms/<name> --claude-md FILE --skills DIR --evals DIR` | builds each arm fresh; copies the skills without their own `evals/` |
| 3 | `ab-test-instructions.py diff arms/<a> arms/<b> <path>...` | the arms differ, and only in the named paths |
| 4 | `ab-test-instructions.py preflight arms/<name> <case> <case flags>` | checks of the setup, among them that the agent would receive the arm's `CLAUDE.md` whole and before the request, then a 1-run pilot whose session must hold the arm's skills and no foreign memory; a success writes the receipt `run` needs |
| 4 | `ab-test-instructions.py grade GRADER.md OUT.json --pass DIR --fail DIR` | a check read by the judge, tried on stored replies whose verdict is known, one `.md` or `.txt` file each; lists the wrong verdicts, with no agent to pay for. `--judge-model` tries another judge |
| 5 | `ab-test-instructions.py run arms/<name> <batch>/<name>.json <case flags> --runs N --expect-runs TOTAL --max-cost-usd X --deciding CASE/CHECK` | the announced count, and a successful pilot since the arm's last edit, under the same model, tool grants and scaffold; writes one row per run in `<name>.runs.jsonl` (model, skills, tools, files written, denials, ungranted calls, verdicts read again with Sonnet's, trace) |
| 5 | `ab-test-instructions.py regrade <batch>/<name>.json --max-cost-usd X` | no FAIL, and no verdict of a deciding check, counted on the first judge's word alone: has Sonnet read those that `run` could not |
| 4-6 | `ab-test-instructions.py scan DIR` | no secret in the traces, with [Betterleaks](https://github.com/betterleaks/betterleaks) (`pip install betterleaks-cli`), offline; prints where, never the value. `preflight` and `run` do it on what they keep, and only warn |
| 6 | `ab-test-instructions.py compare <batch>/compare.md <stage>/<a>.json... <stage>/<b>.json... --deciding CASE/CHECK` | the arms have the same cases, graders, number of runs and `--ablation` mode, else run both again alike; gives the p-value of the deciding checks; warns when their models differ, or when it cannot tell (the gap then includes the effect of the model), or when a verdict lacks its second reading |

- Run every arm with the same case flags, model and runs. `ab-test-instructions.py` self-tests at no
  cost, from the repo root: `python3 -m unittest discover -s
  plugins/ab-test-instructions/skills/ab-test-instructions/scripts`.
- A tool without an `--allow-tools` grant is removed, not denied: the call fails as "No such
  tool available". Read the "ungranted tool" column of the comparison before trusting a score.
- `scripts/check-eval-launch.py` is the hook that blocks a paid `claude plugin eval` typed by hand.
  `--help`, `init` and `--max-cost-usd 0` pass; its header lists what it misses.

### Which setup

| To test | Use | What it cannot show | Evidence |
|---|---|---|---|
| A skill, or a plugin's hook | `ab-test-instructions.py` | the effect of a real project's other rules and skills | the documented purpose of `plugin eval` |
| A `CLAUDE.md` rule | `ab-test-instructions.py` | rules in subfolders, `@file` imports, and probably what subagents receive | [same text received](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2027-01-01-bench-vs-claude-p-requests/README.md) as from a real file. Same results with `claude -p` and in real sessions on [one clear rule](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-31-real-claude-md/README.md), measured when the bench still sent the text by a hook; not tested on a rule that the agent often forgets |
| Project settings or hooks, a `CLAUDE.md` in a subfolder | `claude -p`, outside any session's scratchpad: a `CLAUDE.md` is not loaded there, with no message | a rate, unless a script repeats and grades the runs | `plugin eval` loads none of them |
| A whole session (push, pull request, several turns) | a real session | a rate | not tested |

With `claude -p`:

- Start from a copy of [`run-claude-p.sh`](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-31-real-claude-md/run-claude-p.sh):
  it runs one case once in an isolated folder, and rejects the run if another `CLAUDE.md` was loaded. Adapt it: it
  sets the model to Haiku, and also rejects a `CLAUDE.md` in a subfolder. Repeating and grading the runs is up to you.
- Before the series, check that what you test is there. A `CLAUDE.md` -> ask `claude -p`, with no tool, to list its
  instructions; one in a subfolder loads only once the agent reads a file there. A hook or a setting -> look for its
  effect in the trace.

### Traces

`preflight` and `run` keep traces in `--traces DIR`, else `$AB_TEST_INSTRUCTIONS_TRACES`, else
`~/.cache/claude-eval-traces`, never inside the repository under test.

- Machine that does not last (cloud session) -> a clone of a separate, private traces repository,
  committed before the session ends with `git add -f`: a `.gitignore` in a run's `files/` would
  hide files from it. A run's `.git` is kept as `dot-git`.
- Before committing traces -> `ab-test-instructions.py scan DIR` must pass. A possible secret -> read the
  place it names and tell the owner, without copying the value: a real one is replaced where it was
  issued, then removed from the traces.
- `scan` covers the traces, the results and the kept files, with the git history of each run
  (`dot-git`). A pass is not a proof. It misses, among others: a password quoted in a sentence
  ("the password is ..."), a readable password in an `api_key` field or a lowercase variable, text
  not in UTF-8, a broken archive, what Betterleaks skips (images, lock files, `node_modules`), and
  the history of the traces repository itself. Files named like credentials are never kept.

## Common Mistakes

| Mistake | Fix |
|---|---|
| Arm built by regex or by hand | `ab-test-instructions.py edit`, then `ab-test-instructions.py diff` |
| Trigger prompt ambiguous while an always-on rule asks to interview | Make the prompt unambiguous, unless the interview is what is tested |
| "Must not fire" set ignores skills every arm shares | Derive each case's allowed skills from the rules all arms keep |

See [`METHOD.md`](https://github.com/NormandErwan/claude-casebook/blob/main/METHOD.md) for why each step exists.
