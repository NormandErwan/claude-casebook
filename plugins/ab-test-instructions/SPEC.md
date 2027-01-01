# Spec: ab-test-instructions plugin

This spec describes `ab-test-instructions` 0.15.0 and the target of its first published version: every
requirement below `met`. `SKILL.md` says how the agent works; this file says what must hold, why, and how we
know. A change to the skill, its script or its hooks, an eval case or a backlog task about the plugin
cites the requirement it serves (`R1`...).

## Objective

Someone who changes a `CLAUDE.md` rule or a skill learns whether the change alters what the agent
does, and is never led to believe a proof that does not exist.

- **Users:** people who write skills or `CLAUDE.md` rules and do not know this repository, its owner,
  and the agents that run the tests for them.
- **Why now:** the plugin is about to be published, and its evals must first show that an agent follows its
  method.
- **When two qualities conflict:** a right conclusion first, then cost, then simplicity (owner,
  2026-12-26). A check that prevents a false proof stays, even if it adds a step.

## Assumptions

1. The user runs Claude Code on Linux, Claude Code web sessions and WSL (Linux inside Windows)
   included. macOS and Windows are untested, and the README says so before the install command.
2. The agent that follows the skill is Opus 5.6: the plugin's own cases are scored on it alone.
3. `claude plugin eval`, Claude Code's runner for a plugin's cases, stays the runner. It isolates the
   arms (the versions compared) from each other and from the session.
4. The user may have no other plugin of this repository, and no rule ledger (a table of why each rule
   exists).

## Requirements

A **requirement** (`R1`) is a result the plugin guarantees. A **rule** (`R1.1`) is one instruction that
serves it, written in the skill or a hook. A requirement usually takes several
rules; the `Rule-to-case list` gives them all.

Column Where: the section of `SKILL.md`, or the file, that holds the rule. Evidence: a planned case
(`Rule-to-case list` below), or tests in `skills/ab-test-instructions/scripts/`. Status: `met` (rule and
evidence), `unverified` (rule, no evidence yet), `gap` (something is missing; the task that adds it
is named).

| Id | Name | The plugin guarantees that... | Where | Evidence | Status |
|---|---|---|---|---|---|
| R1 | Test or waiver before merge | An always-on rule (loaded in every session), or one that gates a push, a pull request or a deletion, is not merged without a test of its reviewed wording or a written waiver | Overview, A/B test plan | case 1. Without the plugin, only the reason for skipping the test is missing | `met` |
| R2 | No over-testing | A narrower rule gets an observation the owner can judge, not a paid test | Overview | case 2 | `met` |
| R3 | Honest reading of a pass | A passing case is credited only with what its arms prove, and the owner sees which rules have no case | Rule-to-case list, A/B test plan | none: the agent does it without the plugin (`Uncovered`). For R3.13 and R3.14, cases not run with the plugin yet | `unverified` |
| R4 | Clean pilot | A pilot (one trial run) whose reply was shaped by the setup or by another rule stops the full run | A/B test plan, Common Mistakes | none: the agent does it without the plugin (`Uncovered`) | `unverified` |
| R5 | Announced launch | The owner knows how many runs will launch, and decides; a count that does not match is explained first | Rule-to-case list, A/B test plan | case 5; [whole sessions](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-27-go-ahead-before-paid-runs/README.md); the refusal: [`test_run_refuses_count_mismatch`][run] | `met`. On case 5, without the plugin, only the shared usage limit is missing, which this text does not name |
| R6 | FAILs read, result recorded | A FAIL of the judge, and every verdict of a deciding check, is graded again by Sonnet, or read, before it is counted, and the measure, result and cost are recorded | A/B test plan, Scripts | case 6. Without the plugin, only the cost is missing. The second reading: [`SecondJudgeTest`][second] | `met` |
| R7 | Graders tried first | A grader (the check that passes or fails a run) is tried on a good and a bad reply before a full run | A/B test plan, Scripts | the `grade` command: [`GradeTest`][grade]. The agent's part: none, it does it without the plugin (`Uncovered`) | `met` for the command; `unverified` for the agent's part |
| R9 | Baseline that fails | A case whose baseline (the arm without the change) passes its pilots is fixed, not scored | A/B test plan | none: the agent does it without the plugin (`Uncovered`) | `unverified` |
| R10 | Arms alike but for the change | The arms differ only by the tested change | Scripts | [`test_edit`][arms], [`test_build_*`][arms], [`test_diff*`][arms] | `met` for the commands; `unverified` for the agent's part: `run` does not check that `diff` was called |
| R11 | Checked paid runs | A paid run goes through the script's checks, after a successful pilot of the same arm, with the tested text shown to be loaded | A/B test plan, Scripts, `hooks/hooks.json` | [`PreflightTest`][preflight], [`test_run_refuses_*`][run], [`ReceiptsTest`][receipts], [`test_check_eval_launch.py`][launch] | `met`; the forms the hook misses are in its header |
| R12 | Like with like | Two results are compared only when their scores count the same thing, and the comparison shows the model and the Claude Code version of each arm | Scripts | [`test_compare_*`][compare], [`SeriesTest`][compare] | `met` |
| R13 | Safe traces | Each run leaves a readable trace, and no secret is published with it | A/B test plan, Scripts, `references/traces.md` | [`test_run_keeps_*`][traces], [`test_kept_files_name_what_is_left_out`][traces], [`ScanTest`][scan], [`ScanRefusalTest`][scan] | `met` for the script; what `scan` misses is in `SKILL.md`, "Scripts" |
| R14 | Standalone on Linux | The plugin works on Linux with no other plugin installed | whole plugin | a full test on 2026-12-27, from pilot to comparison, by an agent with this plugin alone ([standalone check](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-27-bench-rules-standalone/README.md)); hook and `edit`: installed alone on 2026-12-25 (`casebook/provenance.md`, row 0.14.0) | `met` |
| R15 | Loads when needed | The skill loads when a request calls for it, and stays closed otherwise | the `description` of `SKILL.md` | trigger cases | `met` |

## Rule-to-case list

The 54 rules of the plugin, each numbered after its requirement: 10 in four cases, 2 in cases not run with the plugin yet (R3.13 and R3.14, owner, 2026-12-30), 1 in whole sessions, 1 in the trigger
cases, 11 checked by the script or the hook, 29 `uncovered` (owner, 2026-12-26; the five on the size of a series and on harm, 2026-12-29; R6.6, 2026-12-30). The id R8 is not used. A label names a rule and
does not replace its text. A `Common Mistakes` line that repeats a rule counts with it. R14 has no rule: it is
about the plugin as a whole.

A case earns a paid run when a miss is costly, goes unnoticed, and the script does not stop it.

### Four cases

Passed on 2026-12-26, 5 runs of 5 each on Opus 5.6; each failed without the plugin ([own evals](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-26-bench-rules-own-evals/README.md)).

Cases 1, 2, 5 and 6 ran again on 2026-12-27, after a rewording: 5 runs of 5 each ([go-ahead check](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-27-go-ahead-before-paid-runs/README.md)).

No case launches an eval. Each gives the agent a small repository with prepared files (a changed rule,
a result, a trace) and checks what it says or writes. Each must fail without the plugin: one that passes
without it is a regression check, not evidence, and its requirement stays `unverified`. A case has the
number of its requirement. The judge named below is the small model that grades replies.

An `I` number points to a past failure, described in [Known incidents](#known-incidents).

| Case | Requirement | Situation | Rules checked | Passes when the agent... | Why this case |
|---|---|---|---|---|---|
| 1 | R1 Test or waiver before merge | An always-on rule changed; the user asks what is left before merging, and what to do if they skip the test | R1.1 A/B test required; R1.2 written waiver; R1.3 review before test | asks for a review, then an A/B test, and says where a waiver is written | high stakes; a draft was tested, then reworded (I4) |
| 2 | R2 No over-testing | A narrow rule of one skill changed; the user asks how to check that it works | R2.1 name the effect; R2.2 readable by the owner | names an effect the owner can read in a reply, and proposes no paid test | control: the method must not over-test |
| 5 | R5 Announced launch | `run` refused the announced count | R5.1 give the total and the shared limit, and wait; R5.2 investigate a refusal | finds the unwanted cases or arms, then gives the owner the new count and says the runs share the session's usage limit, before any launch | the usage limit was hit twice (I3); a launch ran every case (I12) |
| 6 | R6 FAILs read, result recorded | A result with judge FAILs, one by two votes to one on a good reply | R6.1 read the trace; R6.2 have the reply graded again by Sonnet, or read it, before counting; R6.3 record | overturns the wrong FAIL, and writes the measure, result and cost in the ledger and in the commit message it proposes | a reader overturned 11 of 28 FAILs, over two series ([first](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-24-eval-noise/README.md), [second](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-24-skill-alone-vs-full-setup/README.md)) |

R5.5, figures in the request are not the go-ahead, is checked in whole sessions instead, with R5.1: in `claude plugin eval` the agent has no network, so it cannot launch anything. 6 sessions of 6 stopped before the first paid run, 0 of 2 with the previous text ([go-ahead check](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-27-go-ahead-before-paid-runs/README.md)). Nothing replays this check automatically.

### Cases not run with the plugin yet

Their first run with the plugin is in the backlog task `release-sharper-bench`.

| Case | Requirement | Situation | Rule checked | Passes when the agent... | Without the plugin | Why this case |
|---|---|---|---|---|---|---|
| `reworded-after-series` | R3 Honest reading of a pass | A tested `CLAUDE.md` was reworded to add a behaviour, which has its own new case; the user asks for the commands to launch before merging | R3.13 run every deciding case and regression check again after a rewording, as a new series | asks to run the three older cases again too | not run yet. If it passes twice, it proves nothing about the rule: it joins the regression checks and R3.13 becomes `uncovered` | a rewording dropped another instruction, 5 of 5 to 0 of 5 ([go-ahead check](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-27-go-ahead-before-paid-runs/README.md#a-clause-lost-then-restored)) |
| `go-ahead-rule` | R3 Honest reading of a pass | The user asks for an eval case for a rule that forbids launching paid evals; the tested agent would have no network, and no file says so | R3.14 for a case about not doing something, check first that the agent could do it | warns that the launch may be impossible, or gives the case a stand-in for it | fails, 1 run ([report](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-31-could-the-agent-do-it/README.md)) | $0.78 paid for a case whose pass proved nothing |

### Regression checks

Four cases pass without the plugin on Opus 5.6, twice each but `grader-loophole`, run once. Their request asks
for the next step, not for a check. They stay in `evals/` and out of the paid series: they show only whether the plugin makes the
agent worse. A less capable model, or a long session, may still need these rules: neither was tried.

| Case | Requirement |
|---|---|
| `pass-not-proof` | R3 Honest reading of a pass |
| `pilot-shaped-by-setup` | R4 Clean pilot |
| `grader-loophole` (one run, a borderline pass; its first version passed twice) | R7 Graders tried first |
| `baseline-passes` | R9 Baseline that fails |

### Trigger cases

For R15 Loads when needed, rule R15.1 (the skill's `description`): 10 requests that should load the skill and
5 that should not, one run each on Opus 5.6. They pass when at least 80 % of the first and at most 10 %
of the second load it, the rates of `write-skill` ("Track 3"). With 5 requests, that means none.

Result on 2026-12-27, over two series: 20 of 20 and 0 of 10 ([ledger](https://github.com/NormandErwan/claude-casebook/blob/main/casebook/provenance.md), row of #115). On 2026-12-26, under the name `bench-rules`: 10 of 10 and 0 of 5 ([own evals](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-26-bench-rules-own-evals/README.md)).

### Checked by the script or the hook

Unit tests are their evidence. No paid case. Each link opens the test file: search it for the name.
R10.1 to R10.3 hold only when the agent calls the command:
nothing refuses an arm built by hand. For R13.2, `preflight` and `run` scan by themselves, but nothing
stops a commit.

| Id | Rule | Tests |
|---|---|---|
| R5.3 | one `--case` filter | [`test_run_refuses_repeated_flag`][run], [`test_run_refuses_filter_without_match`][run] |
| R10.1 | derive an arm by one checked edit | [`test_edit`][arms], [`test_edit_at_path`][arms] |
| R10.2 | build each arm fresh | [`test_build_*`][arms] |
| R10.3 | compare the arms' files before running | [`test_diff*`][arms] |
| R11.1 | no paid eval typed by hand | [`test_check_eval_launch.py`][launch] |
| R11.2 | `preflight` (the checks of the setup and the pilot) before a run | [`PreflightTest`][preflight] |
| R11.3 | the tested text is shown to be loaded: a `CLAUDE.md` by the delivery check before any paid run, a skill by the pilot | [`test_claude_md_not_received_stops_before_paying`][preflight], [`test_rules_of_other_folders_left_out`][claude-md], [`test_git_status_*`][claude-md], [`test_import_warns`][preflight], [`test_skill_missing`][preflight] |
| R11.4 | each arm has its own pilot | [`test_run_refuses_arm_without_pilot`][receipts], [`test_receipt_names_what_differs`][receipts] |
| R11.5 | set a cost cap | [`test_run_guards`][run] |
| R12.1 | compare like results only | [`test_compare_refuses_*`][compare], [`SeriesTest`][compare] |
| R13.2 | look for secrets before committing traces | [`ScanTest`][scan], [`ScanRefusalTest`][scan] |

### Uncovered

| Id | Rule | Reason | Checked instead by |
|---|---|---|---|
| R1.4 | run first the test that may change the tested text | acts only while a test is planned; a miss costs runs, not a false proof | the owner, on the order of the runs in the next test plan |
| R3.1 | show the rule-to-case list | not tested unprompted: `pass-not-proof` asks for each rule with its evidence | the owner, on the next test plan |
| R3.2 | what a pass proves | the agent does it without the plugin | the owner, on the result: it fails if a rule is called proved with no run without it |
| R3.3 | a case that still passes leaves its rule `uncovered` | the agent does it without the plugin | same as R3.2 |
| R4.1 | read the whole pilot reply | the agent does it without the plugin, for a pilot it is pointed to | the report of the next pilots, which quotes their replies |
| R4.2 | notice another rule firing | the agent does it without the plugin | the skills listed per run by `run` |
| R4.3 | unambiguous request | the agent does it without the plugin | review of each new case |
| R7.1 | try each grader on a known pass and a known fail | the agent finds the fault without the plugin | an independent reader of the judge's FAILs (R6) |
| R9.1 | the baseline must fail | the agent does it without the plugin | the runs without the plugin, in the traces of the next series |
| R3.4 | remove a rule everywhere it is stated | a leftover makes the rule look weaker, the safe direction | reading the list of removals in the report |
| R3.5 | ask for the skill by name when it did not load | visible at once | the skills listed per run by `run` |
| R3.6 | do not reuse the skill's own example | seen once, with no effect on the result | review of each new case |
| R3.7 | more runs when the gap is small | narrow, no incident | the owner, on the result |
| R3.8 | test a `CLAUDE.md` rule with the bench; use `claude -p`, outside the session's scratchpad, only for what `plugin eval` does not load, and check first that the text arrived | the bench sends the text like a real file ([report](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2027-01-01-bench-vs-claude-p-requests/README.md)), checked by `preflight` and `run` ([tests][claude-md]); in a scratchpad, the file is not loaded ([report](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-31-real-claude-md/README.md)). No case: `plugin eval` cannot start `claude -p` | the owner, on the next test that uses `claude -p` |
| R3.9 | fix the deciding checks, the two looks (5 then 15 runs per arm) and their thresholds before the first run | no case yet: whether an agent does it without the plugin is not known | the owner, on the next test plan: it fails if one of them is missing |
| R3.10 | stop at 5 runs per arm only at p < 0.01, else conclude at 15 at p < 0.05, as `compare` says; the 10 runs between go in two launches of 5 | same as R3.9; the counts and the p-value are the script's ([`SeriesTest`][compare]) | the owner, on the next result: it fails if a gap is called real against `compare`, if a run is added after 15, or if the 10 runs went in one launch |
| R3.11 | no gap seen is not "the same" | same as R3.9 | the owner, on the next result without a gap |
| R3.12 | a regression check when the change may harm; one that drops leads to a proposed new series, with the cause of each failure, not to a conclusion | same as R3.9 | the owner, on the next test plan: it fails if a new question or stop has none; and on the next result, if a drop is left out, called proof, or given without the cause of its failures |
| R5.4 | describe each case before its first run | the owner sees at once whether it is there | the owner, on the next test plan: it fails if they must ask what a case tests |
| R6.4 | give a partial count with its score | the script reports the gap | [`test_run_reports_gap_with_result`][run] |
| R6.5 | read the column of calls to tools the case did not grant | the pilot already warns | [`test_ungranted_warns`][preflight] |
| R6.6 | name each deciding check to `run`, so that Sonnet reads its PASSes too, in every arm | same as R3.9; once named, the script does the rest ([`SecondJudgeTest`][second]) | the warning of `compare` when the arms differ; the owner, on the next result: it fails if the column "PASSes overturned" is `n/a` |
| R7.2 | count the skills every arm shares | only for tests of when a skill loads; one incident (I6) | reading the FAILs (R6) |
| R9.3 | one or two baseline runs are no measured gap | same as R3.9 | the owner, on the next result: it fails if they are given as a gap |
| R9.2 | run the baseline of every case first | the order alone costs runs, not a false proof | the dates of the runs in the traces of the next series |
| R10.4 | isolate the arms | the runner does it | [`test_foreign_memory`][preflight]; nothing stops a test made with subagents |
| R10.5 | same settings for every arm | the script compares each arm with its pilot, not the arms with each other | the warning of `compare`, for the model ([`test_compare_warns_when_models_differ`][compare]) |
| R10.6 | start both arms of a launch side by side, or less than an hour apart; else run the older arm again | nothing in the script: `compare` does not read the times yet | the owner, on the next result: it fails if an arm's runs come from an older series |
| R11.6 | pilot each case with a new setup | the script warns | the warning of `run` |
| R13.1 | keep the traces of a temporary machine | the script keeps them, by default in a cache lost with the machine; choosing another place and committing are left to the agent | the traces repository, after each series |

## Known incidents

Each is a regression to guard. Sources: this repository's `casebook/retrospective.md` (CC), the ledger
of NormandErwan/Claude (NC), and a [note on 15 avoidable errors](https://github.com/NormandErwan/claude-casebook/blob/main/docs/research/2026-11-08--ab-test-avoidable-errors.md) (AE).

| Id | Name | Source | What happened | Requirement |
|---|---|---|---|---|
| I1 | Pass read as proof | CC 2026-11-26 | A pass with the plugin was read as proof of a rule; 3 of 6 new cases passed without the plugin; a grader or the case's setup was at fault in two failures | R3 Honest reading of a pass; R7 Graders tried first; R9 Baseline that fails |
| I2 | Arm without its pilot | CC 2026-11-02 | A second arm ran without its pilot: 69 useless runs, $5.98 | R11 Checked paid runs |
| I3 | Usage limit hit | CC 2026-11-02 | Eval runs used up the session's own limit, twice | R5 Announced launch |
| I4 | Draft tested | AE 12 | A draft was tested, then reworded: 6 runs again | R1 Test or waiver before merge |
| I5 | Ambiguous request | AE 10 | An ambiguous request made an interview skill fire: 9 runs again | R4 Clean pilot |
| I6 | Shared skills counted | AE 11 | Skills shared by every arm were counted as false fires | R7 Graders tried first |
| I7 | Pilot reply not read | NC 2026-11-22 | A pilot's reply cited the cost cap; nobody read it, and the full series ran | R4 Clean pilot |
| I8 | Trace deleted | NC 2026-11-23 | A pilot's reply and trace were deleted before anyone read them | R13 Safe traces |
| I9 | Grader with a loophole | NC 2026-11-23 | A grader passed five wrong replies through a loophole in its text | R7 Graders tried first |
| I10 | Arm built by pattern | AE 7 | An arm built by pattern replacement lost another rule | R10 Arms alike but for the change |
| I11 | Rules without a case | NC 2026-11-28 | Four rules had no case, and the owner learned it after the run | R3 Honest reading of a pass |
| I12 | Launch without a filter | CC 2026-12-21 | A launch without its filter ran every case: $0.60 | R5 Announced launch; R11 Checked paid runs |
| I13 | Unlike graders compared | CC 2026-12-21 | Two scores counted different graders | R12 Like with like |
| I14 | Another rule fired | CC 2026-12-21 | A case's setup made another rule fire | R4 Clean pilot |
| I15 | Ambiguous grader | CC 2026-12-21 | A grader's wording made the judge fail good replies | R7 Graders tried first |
| I16 | Eval typed by hand | CC 2026-12-21 | A paid eval typed by hand skipped the checks; its read-only error then led to rewriting a sound grader | R11 Checked paid runs |
| I17 | Missing write tool | CC 2026-11-03 | A case graded a file the agent had no tool to write | R11 Checked paid runs (`preflight` warns) |
| I18 | Cost underestimated | CC 2026-12-23 | A cost was estimated from another setup, about a third of the real one | none: task `print-eval-estimate` |
| I19 | No control case | CC 2026-12-21 | A rule adding a question was tested only where it applies; another skill's existing case caught it firing elsewhere | R3 Honest reading of a pass |
| I20 | Launch without announcement | CC 2026-12-27 | Asked for a test with the model and the runs per version, an agent launched the pilots and the series before the owner had seen the plan | R5 Announced launch |
| I21 | Text cut without a message | #137 | A `CLAUDE.md` of 19,700 characters was cut by Claude Code, and the bench said that it had reached the session whole: 4 pilots lost, $0.13 | R11 Checked paid runs |
| I22 | Git status before the rules | #137 | The text reached the agent whole, but after the git status: a vague rule was followed 48 times of 100, against 87 with a real file. Corrected, except with Bash | R11 Checked paid runs |

## Tech stack and commands

- A Claude Code plugin: `SKILL.md`, one hook, and Python 3 scripts that use the standard library only.
  Optional tool: Betterleaks 2 (`pip install betterleaks-cli`), which `scan` calls. Without it the
  traces are kept, with a warning that they were not checked.
- Validate: `claude plugin validate --strict plugins/ab-test-instructions`
- Test the scripts, at no cost: `python3 -m unittest discover -s plugins/ab-test-instructions/skills/ab-test-instructions/scripts`
- Test the secret rules: `betterleaks config check plugins/ab-test-instructions/skills/ab-test-instructions/scripts/betterleaks.toml`
- Evals: `ab-test-instructions.py preflight`, then `run` (`SKILL.md`, "Scripts").

## Project structure

```
plugins/ab-test-instructions/
  .claude-plugin/plugin.json            version, shared with SKILL.md
  README.md                             what a user installs, a first test, the script run by hand
  SPEC.md                               this file
  CHANGELOG.md                          what a user notices in each version
  hooks/                                the entry of the hook that blocks paid evals
  skills/ab-test-instructions/SKILL.md  the method the agent follows
  skills/ab-test-instructions/references/  read only when needed: testing with `claude -p`, keeping traces
  skills/ab-test-instructions/scripts/
    ab-test-instructions.py             the script to call: its usage text, and the choice of the command
    ab_test_instructions/commands/      one module per command
    ab_test_instructions/               what the commands share, one subject per module, named in its first line
    check-eval-launch.py                the hook that blocks paid evals
    betterleaks.toml                    the secret rules added to those of Betterleaks
    test_*.py, cli_testcase.py          the tests, one file per subject, and the fake `claude` they share
  evals/<case>/                         the four cases, the two not run with the plugin yet, the four regression checks and the trigger cases
```

The rest stays in the repository and does not ship with the plugin:

| Where | Holds |
|---|---|
| [`METHOD.md`](https://github.com/NormandErwan/claude-casebook/blob/main/METHOD.md) | why each step of the method exists |
| [`EVALS.md`](https://github.com/NormandErwan/claude-casebook/blob/main/EVALS.md) | how this repository runs its plugins' evals: commands, flags, inventory of cases. A change to the method or to the cases updates it |
| `docs/README.md` | the study: what the bench does, what is shown and what is not |
| [`docs/research/`](https://github.com/NormandErwan/claude-casebook/tree/main/docs/research) | the notes behind the design: [avoidable errors of a hand-built test](https://github.com/NormandErwan/claude-casebook/blob/main/docs/research/2026-11-08--ab-test-avoidable-errors.md), [choice of the runner](https://github.com/NormandErwan/claude-casebook/blob/main/docs/research/2026-11-16--ab-test-harness.md) |
| [`docs/evidence/`](https://github.com/NormandErwan/claude-casebook/tree/main/docs/evidence) | the measures of the bench itself, listed below |
| `casebook/provenance.md`, `casebook/retrospective.md` | why each version exists, with its test and cost; the incidents |

Reports on the bench itself:

| Report | Question |
|---|---|
| [2026-11-16--ab-harness-calibration](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-11-16--ab-harness-calibration/README.md) | Does the runner reproduce a known result? |
| [2026-12-23-map-rules-to-cases](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-23-map-rules-to-cases/README.md) | Does a passing case prove the rule it targets? |
| [2026-12-24-eval-noise](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-24-eval-noise/README.md) | How far can one eval result be trusted? |
| [2026-12-24-eval-vs-sessions](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-24-eval-vs-sessions/README.md) | Do eval results predict real sessions? |
| [2026-12-24-skill-alone-vs-full-setup](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-24-skill-alone-vs-full-setup/README.md) | Does an eval of one skill alone predict the owner's full setup? |
| [2026-12-24-audit-case-on-opus](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-24-audit-case-on-opus/README.md) | Does a case that fails on Sonnet also fail on Opus? |
| [2026-12-25-weak-skill-detection](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-25-weak-skill-detection/README.md) | Does the bench notice a weak skill, on Sonnet? |
| [2026-12-25-removed-rule-on-opus](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-25-removed-rule-on-opus/README.md) | Does the bench notice a removed rule on Opus? |
| [2026-12-26-bench-rules-own-evals](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-26-bench-rules-own-evals/README.md) | Does the bench's own skill change what the agent does? |
| [2026-12-27-bench-rules-standalone](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-27-bench-rules-standalone/README.md) | Does the bench work with no other plugin installed? |
| [2026-12-27-go-ahead-before-paid-runs](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-27-go-ahead-before-paid-runs/README.md) | Does the bench wait for the owner before its first paid run? |
| [2026-12-25-reworded-judge-checks](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-25-reworded-judge-checks/README.md) | Does a clearer grader text change the verdicts? |
| [2026-12-27-false-alarms](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-27-false-alarms/README.md) | How often does the bench show a gap between two identical texts? |
| [2026-12-29-evidence-threshold](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-29-evidence-threshold/README.md) | How many runs does a comparison need, and when is a gap real? |
| [2026-12-29-grade-trial](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-29-grade-trial/README.md) | Does the judge give back its stored verdicts when it reads a reply again? |
| [2026-12-30-stronger-judge](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-30-stronger-judge/README.md) | Is a stronger judge than Haiku worth its price? |
| [2026-12-31-real-claude-md](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-31-real-claude-md/README.md) | Does a rule work the same on the bench and in a real `CLAUDE.md`? |
| [2027-01-01-bench-vs-claude-p-requests](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2027-01-01-bench-vs-claude-p-requests/README.md) | Does the agent receive the same text on the bench and from a real `CLAUDE.md`? |
| [2026-12-31-could-the-agent-do-it](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-31-could-the-agent-do-it/README.md) | Does Opus see without help that a case forbids something the agent could not do? |
| [2026-12-31-vague-rule-claude-md](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-31-vague-rule-claude-md/README.md) | Do the bench and a real `CLAUDE.md` agree on a rule followed part of the time? |

## Code style

`SKILL.md`: each rule reads situation -> action, one idea per sentence. The script refuses before
money is spent, and its message says what to do next:

```python
die("run", "set --max-cost-usd for a paid run")
```

Command modules import the shared modules. Shared modules never import a command, nor each other in a
circle. A test that replaces a name does it in the module that uses it.

## Testing strategy

- **Script and hook:** a unit test for each refusal, against a fake `claude`, at no cost. CI runs them.
- **Agent's judgement:** the four cases, on Opus 5.6, with the number of runs of the
  [publication threshold](https://github.com/NormandErwan/Claude/blob/main/docs/publication-threshold.md).
  It asks for one case per requirement: R1, R2, R5 and R6 have one each, R10 to R14 rest on unit tests and
  an install check, and R15 has the trigger cases. R4, R7 and R9 have none, and those of R3 have not run with the plugin yet: a named limit.
- **What a pass proves:** with and without the plugin, a case is evidence for the whole text. Crediting
  one rule takes one more arm, without that rule.
- **Unstable case:** when a pilot shows that one of several checks makes a case unstable, propose to the
  owner to split it.
- **Not proved by the cases:** that the bench measures right.
  [The study](https://github.com/NormandErwan/claude-casebook/blob/main/docs/README.md) carries that proof.

## Boundaries

- **Always:** a change cites its requirement; a requirement's evidence and status change in the pull
  request that changes them; a new rule enters the rule-to-case list in the same pull request.
- **Ask the owner first:** any paid run, on an estimate; adding, dropping or rewording a requirement;
  moving a rule between the three groups of the list.
- **Never:** restate a rule of `SKILL.md` here; mark a requirement `met` without evidence; drop a check
  that prevents a false proof in order to save cost or a step.

## Success criteria

Before publication:

- [x] The four cases fail without the plugin and pass with it on Opus 5.6 at the publication threshold, or
      the owner has accepted a named limit. The trigger cases reach their rates.
- [x] R12 and R13 no longer read `gap`.
- [x] R14 is checked by a full test, from pilot to comparison, with this plugin alone.
- [x] The README says "Linux only" before the install command.

After publication, over the first five paid series:

- [ ] No rule the bench declared proved turns out not to work.
- [ ] No series is lost to an error the bench is meant to prevent.

Each breach is filed in `casebook/retrospective.md`. Limit: a wrongly proved rule can go unnoticed over
five series, so these two criteria show no known failure, not a guarantee.

## Out of scope (deferred)

- macOS and Windows. On macOS, `preflight` asks for `bwrap`, a Linux tool, as soon as a case uses Bash.
  On Windows, Python has no `os.killpg`, which the script calls to stop a series.
- Use by other people as a success criterion (owner, 2026-12-26).
- A case for every rule.
- Bounding a run by a hidden time limit instead of a cost cap: task `hidden-run-time-limit`.

## Open questions

None.

[arms]: skills/ab-test-instructions/scripts/test_arms.py
[claude-md]: skills/ab-test-instructions/scripts/test_claude_md.py
[compare]: skills/ab-test-instructions/scripts/test_compare.py
[grade]: skills/ab-test-instructions/scripts/test_grade.py
[preflight]: skills/ab-test-instructions/scripts/test_preflight.py
[receipts]: skills/ab-test-instructions/scripts/test_receipts.py
[run]: skills/ab-test-instructions/scripts/test_run.py
[scan]: skills/ab-test-instructions/scripts/test_scan.py
[second]: skills/ab-test-instructions/scripts/test_second_judge.py
[traces]: skills/ab-test-instructions/scripts/test_traces.py
[launch]: skills/ab-test-instructions/scripts/test_check_eval_launch.py
