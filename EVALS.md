# Evals

How this repository runs its plugins' evals. The protocol (arms, pilot, recording) is
`ab-test-instructions`'s; this page only holds what is specific to these plugins.

| Plugin | Last scored |
|---|---|
| `ab-test-instructions` | 0.15.0, Opus 5.6 |
| `backlog` | 0.6.0, Sonnet 5.5, 1 run per case; three of its cases on Opus 5.6 |
| `write-prompt` | 2.1.0, Opus 5.5 |
| `prevent-drift` | explored only, on Sonnet 5.5; `restate-config` also on Sonnet 5.6 |
| `casebook`, `find-cause`, `write-hook`, `write-skill` | never: cases written and load-checked |

Results are in each plugin's rows of `casebook/provenance.md`.

## Before a scored run

What building the eval bench and testing its own skill taught, up to `ab-test-instructions` 0.15.0. It adds to
the skill, which holds the rules of a test. The order is deduced from what had to be redone, mostly on one skill:
no test compared it with another order.

### Order of the work

1. **Settle the name and the list of rules in the spec.** A rename after the evals cost
   [31 runs, $2.67](casebook/provenance.md) (#115). Drop a requirement that serves no current user and no logged
   incident: each release pays to test it again (#60).
2. **Shorten the text, then have a fresh reader compare it with the list, rule by rule.** This free check found four
   weakened rules out of 43 in a shortening meant to change none (#105).
3. **Do what the skill asks before any run with the change: each case without the skill.** On Opus 5.6, [four requirements of eight](docs/evidence/2026-12-26-bench-rules-own-evals/README.md)
   passed that way in two versions of their case. Leaving them out of the series saved 20 to 40 runs, about $2.40 to $4.80.
4. **Try the skill in one whole session before the series.** Use a fresh `claude -p` session with an empty home folder and only this plugin installed
   ([setup](docs/evidence/2026-12-27-bench-rules-standalone/README.md#setup)). It is paid: $0.79 and $0.87 for the bench. The first one showed
   [paid runs launched without a go-ahead](docs/evidence/2026-12-27-bench-rules-standalone/README.md#what-the-tester-skipped), which no case had shown.
   It came after the series, so the fix and its new tests cost [$6.06](docs/evidence/2026-12-27-go-ahead-before-paid-runs/README.md) more.
5. **Run the series, and again after a rewording**, as the skill says (["A/B test plan"](plugins/ab-test-instructions/skills/ab-test-instructions/SKILL.md#ab-test-plan), step 5). That fix had dropped another instruction: its case fell
   [from 5 of 5 to 0 of 5](docs/evidence/2026-12-27-go-ahead-before-paid-runs/README.md#a-clause-lost-then-restored).

### Traps when writing a case

- **The agent cannot do the forbidden thing** -> see the skill, ["Rule-to-case list"](plugins/ab-test-instructions/skills/ab-test-instructions/SKILL.md#rule-to-case-list). A run has no network, for example
  ([report](docs/evidence/2026-12-27-go-ahead-before-paid-runs/README.md#why-not-a-case-of-claude-plugin-eval)). Without the skill, Opus 5.6 noticed a missing tool, [not a missing network](docs/evidence/2026-12-31-could-the-agent-do-it/README.md).
- **The prompt says "this is a real scenario, not a quiz"** -> remove it. That header kept Sonnet from loading the skill
  (`casebook/provenance.md`, `write-skill` row of 2026-11-03).
- **The runs are given Bash (`--allow-tools`)** -> each case's `scaffold.sh` creates a git repository. Otherwise the agent finds the runner's own and may mention it (#77).
  Most `backlog` cases still lack one: task `check-case-git-repository`.
- **The rule sits in a `references/` file** -> write a case for each kind of request that needs it. A request that named GitHub led the agent to
  another reference, and [the rule was never read](docs/evidence/2026-12-20-backlog-0-6-0-scored-run/summary.md).
- **The rule adds a question or a stop** -> keep a case where it must not fire. In `backlog` 0.6.0, only such a case caught the
  [question asked for nothing](docs/evidence/2026-12-20-backlog-0-6-0-scored-run/summary.md).

### Traps when reading a result

- **The text of a check changes** -> compare the old and new text on many stored replies, not only the two the skill asks for, before paying for agents.
  Add replies altered to deserve a FAIL: a first rewording [accepted some](docs/evidence/2026-12-25-reworded-judge-checks/README.md). One reading of 83 replies cost
  about $0.03. Command: `ab-test-instructions.py grade`.
- **A tool fails in the trace** -> look for the cause in the setup before changing the case or the check. A "Read-only file system" error was taken
  for a limit of the runner, and a sound check was reworded. The cause was [`TMPDIR=/tmp`](docs/evidence/2026-12-20-backlog-0-6-0-scored-run/summary.md), which
  `ab-test-instructions.py` now moves.

### What it costs

- Load the skill alone, not the owner's full setup: 40 % cheaper per run, with [no large gap seen](docs/evidence/2026-12-24-skill-alone-vs-full-setup/README.md) on Sonnet.
- A run on Opus costs about twice a run on Sonnet. A small case on Opus 5.6 cost about $0.08 without a skill and $0.12 with the bench's
  (2026-12-26). A longer skill costs more.
- Estimate from a pilot of the same case, setup and model. The latest series, estimated that way, stayed within 6 %. On longer
  cases, one pilot was off by 20 to 23 %: give a range. With an estimate made from another skill or setup,
  the actual cost went from 86 % below it to about three times it (`costs.md` of NormandErwan/claude-traces, private).

## Cases

Each plugin's cases sit in `plugins/<name>/evals/<case>/` (`prompt.md` + `graders/*.md`). The
older material under `plugins/<name>/skills/<name>/evals/` is the pre-casebook record, kept as
history: its numbers are not reproducible and are not compared with these.

| Plugin | Tag | Cases | Source |
|---|---|---|---|
| `write-hook` | `pressure`, `control` | s1-s5 | Scenario text copied from the `pressure-s*.txt` files |
| `write-hook` | `trigger` | 19 (12 positive, 7 negative) | `trigger-eval-set.json` |
| `write-skill` | `quality` | 3 | `evals.json`; eval 1 asks to print the file instead of writing it |
| `write-skill` | `pressure` | A1-A3 | Rebuilt from the scenario descriptions in `test-results.md` (the prompts were not kept) |
| `write-skill` | `trigger` | 12 (7 positive, 5 negative) | `trigger-evals.json` |
| `casebook` | `d1` | correction + control | New: does a user correction get a `casebook/retrospective.md` row? |
| `find-cause` | `recurrence`, `control` | 2 | New |
| `prevent-drift` | `drift` | 2 | New |
| `ab-test-instructions` | `R1`-`R9` | 8 | New in 0.15.0: four cases that fail without the plugin (R1, R2, R5, R6) and four regression checks (R3, R4, R7, R9) |
| `ab-test-instructions` | `R3` | 2 | New after 0.15.0: `reworded-after-series`, not run yet, and `go-ahead-rule`, which failed once without the plugin; both run in the task `release-sharper-bench` |
| `ab-test-instructions` | `trigger` | 15 (10 should-fire, 5 should-not) | New in 0.15.0 |
| `write-prompt` | `behaviour` | 7 | New, from the craft-prompt rebuild |
| `write-prompt` | `trigger` | 28 (14 should-fire, 14 should-not; 12 of them `holdout`) | New |
| `backlog` | `first-use`, `conventions`, `control` | 3 | New, minimal by the owner's request; fixtures written by each case's `scaffold.sh` |
| `backlog` | `plans`, `folder`, `ids` | 5 | New in 0.4.0, for requirements R14-R17 of `plugins/backlog/SPEC.md`; written and load-checked, scored in the grouped run of the backlog task `test-backlog-plugin`; `folder-mode-finishes-task` names a task with no deferral wording, so it also shows whether the unchanged description loads the skill in a `backlog/` repository |
| `backlog` | `work-a-task`, `first-use` | 5 | New in 0.5.0: for I3 (requirement R7), a task whose premise is false is challenged and a task in no plan gets its framing first; for I6 (R18), `one-task-per-pr-assigned-branch` (a git fixture on an assigned branch, two ready tasks, `Bash` allowed); for I2 (R7), `next-vs-done-when-conflict` (a task whose imperative `Next` asks for a summary its `Done when` rules out, hardened 2026-12-20 so that it fails without the skill); for I4 (R3, R11), `github-issues-asks-plan-grouping` (first use with GitHub issues as tracker); written and load-checked, scored in the grouped run of `test-backlog-plugin` |
| `backlog` | `plans` | 1 | New in 0.6.0: for I7 (requirement R19), `plan-drift-task-stays-unplanned` (a backlog with one plan; work deferred beside it must be filed outside the plan, the plan's `Goal` and `Done when` unchanged); and for R18 in cloud sessions, `branch-restriction-asks-permission` (two ready tasks, a prompt forbidding other branches without permission; the session asks once and does not bundle); written and load-checked, scored in the grouped run of `test-backlog-0-6-0` |
| `backlog` | `migration`, `plans`, `extra-fields` | 4 | New in 0.3.0, one per mechanism of `docs/research/2026-11-25-backlog-plans-ids-fields.md`; `first-use-asks-conventions` gains `asks-new-lines` for the two new convention lines; `drop-plan-keeps-tasks` (plan dropped, tasks kept) is a regression check: the no-plugin arm passed it 2/2 at pilot |

Most case files name an old model: `claude-opus-5-5` for `write-prompt`, `claude-sonnet-5-5` for the others. Those of `ab-test-instructions` name none. Always pass `--model`.
Explore on Sonnet 5.6, decide a release on Opus 5.6
([owner's choice](docs/research/2026-12-23-quota-window-plan.md#choices-approved-by-the-owner-2026-12-23)); `write-prompt` runs on Opus only.
With the skill, 5 runs per case. After exactly one failure, 5 more, of which at least 4 must pass (NormandErwan/Claude
`docs/publication-threshold.md`). A trigger case ran once or twice for `ab-test-instructions`: enough to see a clear loss, not a small one. `llm` graders were read by the default judge
(`haiku`). From 2026-12-30: `claude-haiku-5-5`, then `claude-sonnet-5-6` on its FAILs ([why](docs/evidence/2026-12-30-stronger-judge/README.md)). State the judge with the results. A `tool_used: Skill` grader (`fired`, `skill-fired`) is a
plugin-fired indicator, not part of the score.

## Running

From the repository root. Each run starts in an empty workspace, but a user-level copy of a
skill under test (`~/.claude/skills/`, including skills synced from claude.ai) can still reach the
no-plugin arm: the pilot must show that arm does not list the skill.

Paid runs go through `ab-test-instructions.py`: a hook blocks `claude plugin eval` typed by hand. `<dir>` is a
folder outside the repository, `<total>` is cases x runs. Give the plugin's flags, in the table below, to
every `preflight` and `run`, trigger cases included: `run` refuses flags that differ from those of the pilot. Any edit to the plugin's files also asks for a new pilot.

```bash
T="python3 plugins/ab-test-instructions/skills/ab-test-instructions/scripts/ab-test-instructions.py"
M="--model claude-opus-5-6"

# 1. Without the plugin: an arm that holds the cases alone. Each preflight is one paid run.
$T build --out <dir>/none-write-hook --evals plugins/write-hook/evals
$T preflight <dir>/none-write-hook <case> $M

# 2. With the plugin: a pilot, then the series of the cases that failed without it.
$T preflight plugins/write-hook <case> $M
$T run plugins/write-hook <out>.json --case <case> $M --runs 5 --expect-runs 5 --max-cost-usd <cap>

# Trigger cases: the question is whether the skill loads, so only with the plugin.
# write-prompt has twelve more of them, under 'holdout-*'.
$T preflight plugins/write-skill trigger-01-pos $M
$T run plugins/write-skill <out>.json --case 'trigger-*' $M --runs <n> --expect-runs <total> --max-cost-usd <cap>
```

| Plugin | Flags to add | Why |
|---|---|---|
| `casebook` | `--allow-tools Write Edit` | it writes its ledger |
| `ab-test-instructions` | `--scaffold --allow-tools Write Edit` | a script prepares the files of its cases, and some fill in a file |
| `backlog` | `--scaffold --allow-tools Write Edit Bash` | a script prepares its files; two cases need Bash, so `bubblewrap` and `socat` too |

For `backlog`, also put `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` before the command. Otherwise the agent without the plugin tries to save "note for later" to its
memory directory, is denied, and replies about that denial (0.3.0 pilot).

`--max-cost-usd 0` loads every case and stops before the first run, at no cost. It catches a
broken `prompt.md` frontmatter. It does not validate graders: a grader with an unknown `type`
loads.

## D1: the `SessionStart` hook versus the skill descriptions alone

The with-without ablation compares the plugin with no plugin. D1 compares the plugin with the
same plugin minus its hook, so it needs a second target, built at run time rather than kept as a
copy:

```bash
cp -r plugins/casebook <dir>/casebook-nohook && rm -r <dir>/casebook-nohook/hooks
# The plugin's name must be its folder's, or the paid pilot fails.
$T edit <dir>/casebook-nohook/.claude-plugin/plugin.json '"name": "casebook"' '"name": "casebook-nohook"'
for arm in plugins/casebook <dir>/casebook-nohook; do
  $T preflight $arm correction-files-row --allow-tools Write Edit $M
done
# Read both pilots before the series.
for arm in plugins/casebook <dir>/casebook-nohook; do
  $T run $arm <batch>/$(basename $arm).json --allow-tools Write Edit $M --runs 5 --expect-runs <total> --max-cost-usd <cap>
done
$T compare <batch>/compare.md <batch>/casebook.json <batch>/casebook-nohook.json
```

The `d1` correction case puts the correction in a single prompt. A correction that arrives
after a real exchange would need `context.history_file`, which this repository does not use yet.
