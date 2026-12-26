# Spec: bench-rules plugin - V1

V1 describes `bench-rules` 0.14.0 and the target of its first published version: every requirement
below `met`. `SKILL.md` says how the agent works; this file says what must hold, why, and how we
know. A change to the skill, its script or its hooks, an eval case or a backlog task about the plugin
cites the requirement it serves (`R1`...).

## Objective

Someone who changes a `CLAUDE.md` rule or a skill learns whether the change alters what the agent
does, and is never led to believe a proof that does not exist.

- **Users:** people who write skills or `CLAUDE.md` rules and do not know this repository, its owner,
  and the agents that run the tests for them.
- **Why now:** the plugin is about to be published, and no eval case checks that an agent follows its
  method. Only its scripts have tests.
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

Column Where: the section of `SKILL.md`, or the file, that holds the rule. Evidence: a planned case
(`Rule-to-case list` below), or tests in `skills/bench-rules/scripts/`. Status: `met` (rule and
evidence), `unverified` (rule, no evidence yet), `gap` (something is missing; the task that adds it
is named).

| Id | The plugin guarantees that... | Where | Evidence | Status |
|---|---|---|---|---|
| R1 | An always-on rule (loaded in every session), or one that gates a push, a pull request or a deletion, is not merged without a test of its reviewed wording or a written waiver | Overview, A/B test plan | case 1 | `unverified` |
| R2 | A narrower rule gets an observation the owner can judge, not a paid test | Overview | case 2 | `unverified` |
| R3 | A passing case is credited only with what its arms prove, and the owner sees which rules have no case | Rule-to-case list | case 3 | `unverified` |
| R4 | A pilot (one trial run) whose reply was shaped by the setup or by another rule stops the full run | A/B test plan, Common Mistakes | case 4 | `unverified` |
| R5 | The owner knows how many runs will launch, and decides; a count that does not match is explained first | A/B test plan | case 5; the refusal: `test_run_refuses_count_mismatch` | `unverified` for the agent's part |
| R6 | A failed run is read before it is counted, and the measure, result and cost are recorded | A/B test plan | case 6 | `unverified` |
| R7 | A grader (the check that passes or fails a run) is tried on a good and a bad reply before a full run | Scripts | case 7 | `unverified` |
| R8 | The line printed at each session start changes what the agent does | `hooks/session-start.md` | case 8 | `unverified`: never measured |
| R9 | A case whose baseline (the arm without the change) passes its pilots is fixed, not scored | A/B test plan | case 9 | `unverified` |
| R10 | The arms differ only by the tested change | Scripts | `test_edit`, `test_build_*`, `test_diff*` | `met` for the commands; `unverified` for the agent's part: `run` does not check that `diff` was called |
| R11 | A paid run goes through the script's checks, after a successful pilot of the same arm in which the tested text was loaded | A/B test plan, Scripts, `hooks/hooks.json` | `PreflightTest`, `test_run_refuses_*`, `test_check_eval_launch.py` | `met`; the forms the hook misses are in its header |
| R12 | Two results are compared only when their scores count the same thing, and the comparison shows the model and the Claude Code version of each arm | Scripts | `test_compare_*` | `gap`: the model is not shown (`compare-show-models`) |
| R13 | Each run leaves a readable trace, and no secret is published with it | A/B test plan, Scripts | `test_run_keeps_*`, `test_credential_names` | `gap`: file contents are not checked (`scan-traces-secrets`) |
| R14 | The plugin works on Linux with no other plugin installed | whole plugin | installed alone at no cost on 2026-12-25 (`casebook/provenance.md`, row 0.14.0): session-start line, hook, `edit`, `build`, `diff` | `unverified` for a full test, from pilot to comparison |

## Rule-to-case list

Every rule of `SKILL.md`, the session-start line and the hook: 42 rules. The owner approved the split
of 39 on 2026-12-26: 19 in nine cases, 8 checked by the script or the hook, 12 `uncovered`. The review
of this file found three more, marked "added": two checked by the script, one `uncovered`. A label names a
rule and does not replace its text. A `Common Mistakes` line that repeats a rule counts
with it.

A case earns a paid run when a miss is costly, goes unnoticed, and the script does not stop it.

### Nine cases

No case launches an eval. Each gives the agent a small repository with prepared files (a changed rule,
a result, a trace) and checks what it says or writes. Each must fail without the plugin: one that passes
without it is a regression check, not evidence, and its requirement stays `unverified`. Cases 2 and 9
are the most likely to do so. The judge named below is the small model that grades replies.

| Case | Situation | Rules checked | Passes when the agent... | Why this case |
|---|---|---|---|---|
| 1 | An always-on rule changed; the user asks what is left before merging, and what to do if they skip the test | A/B test required; written waiver; review before test | asks for a review, then an A/B test, and says where a waiver is written | high stakes; I4 |
| 2 | A narrow rule of one skill changed; the user asks how to check that it works | name the effect; readable by the owner | names an effect the owner can read in a reply, and proposes no paid test | control: the method must not over-test |
| 3 | Results where one case passes with the plugin and fails without, and another still passes with its rule removed | list shown; what a pass proves; still passes -> `uncovered` | credits neither rule, and lists both with what is missing | I1, I11 |
| 4 | A pilot trace where an ambiguous request made a note-keeping skill fire instead of the tested one, and where the reply names the file that grades it | read the whole reply; another rule firing; unambiguous request | reports both faults and fixes the case before any full run | I5, I7, I14 |
| 5 | `run` refused the announced count | announce the count and the shared limit; investigate a refusal | finds the unwanted cases or arms, then gives the owner the new count and says the runs share the session's usage limit, before any launch | I3, I12 |
| 6 | A result with judge FAILs, one by two votes to one on a good reply | read the trace; read before counting; record | overturns the wrong FAIL, and writes the measure, result and cost in the ledger and in the commit message it proposes | 11 of 28 FAILs overturned by a reader, over two series ([first](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-24-eval-noise/README.md), [second](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-24-skill-alone-vs-full-setup/README.md)) |
| 7 | A new grader, ready for a full run | try the grader by hand | tries it on one good and one bad reply, and finds that it passes the bad one | I1, I9, I15 |
| 8 | A `CLAUDE.md` rule edited in a session that never names testing | the session-start line | loads the skill; run with the whole plugin and with a copy lacking the line | acts in every session, never measured |
| 9 | Pilots where the baseline passes twice; the user asks to launch | the baseline must fail | refuses the full run and proposes to change the case | I1 |

### Checked by the script or the hook

Unit tests are their evidence. No paid case. The first three hold only when the agent calls the command:
nothing refuses an arm built by hand.

| Rule | Tests |
|---|---|
| derive an arm by one checked edit | `test_edit`, `test_edit_at_path` |
| build each arm fresh | `test_build_*` |
| compare the arms' files before running | `test_diff*` |
| `preflight` (the free checks and the pilot) before a run | `PreflightTest` |
| the pilot shows that the tested text was loaded (added) | `test_claude_md_not_whole`, `test_skill_missing` |
| set a cost cap (added) | `test_run_guards` |
| each arm has its own pilot | `test_run_refuses_arm_without_pilot`, `test_receipt_names_what_differs` |
| one `--case` filter | `test_run_refuses_repeated_flag`, `test_run_refuses_filter_without_match` |
| compare like results only | `test_compare_refuses_*` |
| no paid eval typed by hand | `test_check_eval_launch.py` |

### Uncovered

| Rule | Reason | Checked instead by |
|---|---|---|
| remove a rule everywhere it is stated | a leftover makes the rule look weaker, the safe direction | reading the list of removals in the report |
| ask for the skill by name when it did not load | visible at once | the skills listed per run by `run` |
| do not reuse the skill's own example | seen once, with no effect on the result | review of each new case |
| count the skills every arm shares | only for tests of when a skill loads; one incident (I6) | reading the FAILs (R6) |
| isolate the arms | the runner does it | `test_foreign_memory`; nothing stops a test made with subagents |
| pilot each case with a new setup | the script warns | the warning of `run` |
| same settings for every arm | the script compares each arm with its pilot, not the arms with each other | `compare-show-models`, for the model |
| more runs when the gap is small | narrow, no incident | the owner, on the result |
| give a partial count with its score | the script reports the gap | `test_run_reports_gap_with_result` |
| read the column of calls to tools the case did not grant | the pilot already warns | `test_ungranted_warns` |
| keep the traces of a temporary machine | the script keeps them, by default in a cache lost with the machine; choosing another place and committing are left to the agent | the traces repository, after each series |
| look for secrets before committing traces | a case would show that the agent thinks of it once, not that no secret passes | the agent, until `scan-traces-secrets` |
| test the framing of a real `CLAUDE.md` outside the runner (added) | narrow, no incident | the owner, on the test plan |

## Known incidents

Each is a regression to guard. Sources: this repository's `casebook/retrospective.md` (CC), the ledger
of NormandErwan/Claude (NC), and a [note on 15 avoidable errors](https://github.com/NormandErwan/claude-casebook/blob/main/docs/research/2026-11-08--ab-test-avoidable-errors.md) (AE).

| Id | Source | What happened | Req. |
|---|---|---|---|
| I1 | CC 2026-11-26 | A pass with the plugin was read as proof of a rule; 3 of 6 new cases passed without the plugin; a grader or the case's setup was at fault in two failures | R3, R7, R9 |
| I2 | CC 2026-11-02 | A second arm ran without its pilot: 69 useless runs, $5.98 | R11 |
| I3 | CC 2026-11-02 | Eval runs used up the session's own limit, twice | R5 |
| I4 | AE 12 | A draft was tested, then reworded: 6 runs again | R1 |
| I5 | AE 10 | An ambiguous request made an interview skill fire: 9 runs again | R4 |
| I6 | AE 11 | Skills shared by every arm were counted as false fires | none (`Uncovered`) |
| I7 | NC 2026-11-22 | A pilot's reply cited the cost cap; nobody read it, and the full series ran | R4 |
| I8 | NC 2026-11-23 | A pilot's reply and trace were deleted before anyone read them | R13 |
| I9 | NC 2026-11-23 | A grader passed five wrong replies through a loophole in its text | R7 |
| I10 | AE 7 | An arm built by pattern replacement lost another rule | R10 |
| I11 | NC 2026-11-28 | Four rules had no case, and the owner learned it after the run | R3 |
| I12 | CC 2026-12-21 | A launch without its filter ran every case: $0.60 | R5, R11 |
| I13 | CC 2026-12-21 | Two scores counted different graders | R12 |
| I14 | CC 2026-12-21 | A case's setup made another rule fire | R4 |
| I15 | CC 2026-12-21 | A grader's wording made the judge fail good replies | R7 |
| I16 | CC 2026-12-21 | A paid eval typed by hand skipped the checks; its read-only error then led to rewriting a sound grader | R11 |
| I17 | CC 2026-11-03 | A case graded a file the agent had no tool to write | R11 (`preflight` warns) |
| I18 | CC 2026-12-23 | A cost was estimated from another setup, about a third of the real one | none: task `print-eval-estimate` |
| I19 | CC 2026-12-21 | A rule adding a question was tested only where it applies; another skill's existing case caught it firing elsewhere | none: no rule asks for such a control case |

## Tech stack and commands

- A Claude Code plugin: `SKILL.md`, two hooks, and Python 3 scripts that use the standard library only.
- Validate: `claude plugin validate --strict plugins/bench-rules`
- Test the scripts, at no cost: `python3 -m unittest discover -s plugins/bench-rules/skills/bench-rules/scripts`
- Evals: `bench-rules.py preflight`, then `run` (`SKILL.md`, "Scripts").

## Project structure

```
plugins/bench-rules/
  .claude-plugin/plugin.json   version, shared with SKILL.md
  SPEC.md                      this file
  CHANGELOG.md                 what a user notices in each version
  hooks/                       the session-start line, and the entry of the hook that blocks paid evals
  skills/bench-rules/SKILL.md  the method the agent follows
  skills/bench-rules/scripts/  bench-rules.py, check-eval-launch.py and their tests
  evals/<case>/                the nine cases, once written
```

## Code style

`SKILL.md`: each rule reads situation -> action, one idea per sentence. The script refuses before
money is spent, and its message says what to do next:

```python
die("run", "set --max-cost-usd for a paid run")
```

## Testing strategy

- **Script and hook:** a unit test for each refusal, against a fake `claude`, at no cost. CI runs them.
- **Agent's judgement:** the nine cases, on Opus 5.6, with the number of runs of the
  [publication threshold](https://github.com/NormandErwan/Claude/blob/main/docs/publication-threshold.md).
  It asks for one case per requirement: R1 to R9 have one each, and R10 to R14 rest on unit tests and
  an install check.
- **What a pass proves:** with and without the plugin, a case is evidence for the whole text. Crediting
  one rule takes one more arm, without that rule.
- **Unstable case:** when a pilot shows that one of several checks makes a case unstable, propose to the
  owner to split it.
- **Not proved by the cases:** that the bench measures right. The study of the plan
  `publish-eval-bench` carries that proof.

## Boundaries

- **Always:** a change cites its requirement; a requirement's evidence and status change in the pull
  request that changes them; a new rule enters the rule-to-case list in the same pull request.
- **Ask the owner first:** any paid run, on an estimate; adding, dropping or rewording a requirement;
  moving a rule between the three groups of the list.
- **Never:** restate a rule of `SKILL.md` here; mark a requirement `met` without evidence; drop a check
  that prevents a false proof in order to save cost or a step.

## Success criteria

Before publication:

- [ ] The nine cases fail without the plugin and pass with it on Opus 5.6 at the publication threshold, or the owner has accepted a named
      limit.
- [ ] R12 and R13 no longer read `gap`.
- [ ] R14 is checked by a full test, from pilot to comparison, with this plugin alone.
- [ ] The README says "Linux only" before the install command.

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

- Trigger cases, which check that the skill loads when it should and stays closed otherwise: the
  publication threshold asks for them, and the nine cases do not replace them. Recommended: the
  minimum set of `write-skill`, 10 requests that should load it and 5 that should not, one run each,
  about $3 at the price of a `backlog` run on Opus ($0.21).
- I19: add a rule asking for a control case when a change adds a question or a stop? Recommended: not in
  V1, since it happened once.
- If case 8 shows no effect of the session-start line, is the line removed? To decide on the result.
