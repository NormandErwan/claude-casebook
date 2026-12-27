# Evals

How this repository runs its plugins' evals. The protocol (arms, pilot, recording) is
`ab-test-instructions`'s; this page only holds what is specific to these plugins. Only `write-prompt`'s and `backlog`'s cases have been
run in full (results in their rows of `casebook/provenance.md`; `backlog`'s 7 cases at 5 runs per arm on 0.3.0); every other case is written, load-checked, and
unscored.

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
| `write-prompt` | `behaviour` | 7 | New, from the craft-prompt rebuild |
| `write-prompt` | `trigger` | 28 (14 should-fire, 14 should-not; 12 of them `holdout`) | New |
| `backlog` | `first-use`, `conventions`, `control` | 3 | New, minimal by the owner's request; fixtures written by each case's `scaffold.sh` |
| `backlog` | `plans`, `folder`, `ids` | 5 | New in 0.4.0, for requirements R14-R17 of `plugins/backlog/SPEC.md`; written and load-checked, scored in the grouped run of the backlog task `test-backlog-plugin`; `folder-mode-finishes-task` names a task with no deferral wording, so it also shows whether the unchanged description loads the skill in a `backlog/` repository |
| `backlog` | `work-a-task`, `first-use` | 5 | New in 0.5.0: for I3 (requirement R7), a task whose premise is false is challenged and a task in no plan gets its framing first; for I6 (R18), `one-task-per-pr-assigned-branch` (a git fixture on an assigned branch, two ready tasks, `Bash` allowed); for I2 (R7), `next-vs-done-when-conflict` (a task whose imperative `Next` asks for a summary its `Done when` rules out, hardened 2026-12-20 so that it fails without the skill); for I4 (R3, R11), `github-issues-asks-plan-grouping` (first use with GitHub issues as tracker); written and load-checked, scored in the grouped run of `test-backlog-plugin` |
| `backlog` | `plans` | 1 | New in 0.6.0: for I7 (requirement R19), `plan-drift-task-stays-unplanned` (a backlog with one plan; work deferred beside it must be filed outside the plan, the plan's `Goal` and `Done when` unchanged); and for R18 in cloud sessions, `branch-restriction-asks-permission` (two ready tasks, a prompt forbidding other branches without permission; the session asks once and does not bundle); written and load-checked, scored in the grouped run of `test-backlog-0-6-0` |
| `backlog` | `migration`, `plans`, `extra-fields` | 4 | New in 0.3.0, one per mechanism of `docs/research/2026-11-25-backlog-plans-ids-fields.md`; `first-use-asks-conventions` gains `asks-new-lines` for the two new convention lines; `drop-plan-keeps-tasks` (plan dropped, tasks kept) is a regression check: the no-plugin arm passed it 2/2 at pilot |

Cases run `claude-sonnet-5-5`, 5 runs per arm, except `write-prompt`'s: `claude-opus-5-5`, 3 runs
per arm. `llm` graders use the default judge
(`haiku`), stated with the results. A `tool_used: Skill` grader (`fired`, `skill-fired`) is a
plugin-fired indicator, not part of the score.

## Running

From the repository root. Each run starts in an empty workspace, but a user-level copy of a
skill under test (`~/.claude/skills/`, including skills synced from claude.ai) can still reach the
no-plugin arm: the pilot must show that arm does not list the skill.

Paid runs go through `ab-test-instructions.py`: a hook blocks `claude plugin eval` typed by hand. Pilot each
case with `$T preflight <plugin> <case> <case flags>` first. `<total>` is cases x runs x arms.

```bash
T="python3 plugins/ab-test-instructions/skills/ab-test-instructions/scripts/ab-test-instructions.py"

# Pressure, quality, control: --ablation with-without adds the no-plugin arm.
$T run plugins/write-hook <out>.json --case 's*' --ablation with-without --runs 5 --expect-runs <total> --max-cost-usd <cap>

# Trigger cases: the question is whether the skill loads, so one arm only.
$T run plugins/write-skill <out>.json --case 'trigger-*' --runs 5 --expect-runs <total> --max-cost-usd <cap>

# casebook writes its ledger: grant Write and Edit.
$T run plugins/casebook <out>.json --ablation with-without --allow-tools Write Edit --runs 5 --expect-runs <total> --max-cost-usd <cap>

# backlog stages app.py (and BACKLOG.md) with a scaffold script: add --scaffold.
# Auto memory off: otherwise the no-plugin arm tries to save "note for later" to its memory
# directory, is denied, and replies about that denial (backlog 0.3.0 pilot).
# Two cases need Bash, so `bubblewrap` and `socat` too.
CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 $T run plugins/backlog <out>.json --ablation with-without --scaffold --allow-tools Write Edit Bash --runs 5 --expect-runs <total> --max-cost-usd <cap>
```

`--max-cost-usd 0` loads every case and stops before the first run, at no cost. It catches a
broken `prompt.md` frontmatter. It does not validate graders: a grader with an unknown `type`
loads.

## D1: the `SessionStart` hook versus the skill descriptions alone

The with-without ablation compares the plugin with no plugin. D1 compares the plugin with the
same plugin minus its hook, so it needs a second target, built at run time rather than kept as a
copy:

```bash
rm -rf /tmp/casebook-nohook && cp -r plugins/casebook /tmp/casebook-nohook && rm -r /tmp/casebook-nohook/hooks
$T run /tmp/casebook-nohook <out>.json --ablation with-without --allow-tools Write Edit --runs 5 --expect-runs <total> --max-cost-usd <cap>
```

The `d1` correction case puts the correction in a single prompt. A correction that arrives
after a real exchange would need `context.history_file`, which this repository does not use yet.
