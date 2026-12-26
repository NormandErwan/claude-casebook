---
name: bench-rules
version: 0.14.0
description: Use before merging a change to a rule that applies in every session (a CLAUDE.md
  rule, a SessionStart hook's text, a skill description) or to a rule that gates a push, a pull
  request or a deletion; also when about to claim that a rule change works, or when a reviewer
  asks how a rule change was tested.
---

# Bench Rules

## Overview

A rule change is a guess until it is measured. How hard to measure depends on the stakes:

| Change | Required evidence |
|---|---|
| Always-on rule, or a rule gating push, PR or deletion | A/B test before merging |
| Any other rule | Name how its effect will be observed |

An observation counts only when the owner can judge the outcome by reading the reply, without
taking the case apart. Otherwise, A/B test.

The owner may waive a test: write `Test waived: <reason>` in the commit message, and in the rule's
row of the repository's rule ledger (like `casebook/provenance.md`) if it has one.

## Rule-to-case list

Before writing or running a case, list every changed rule and red flag, each with the case that
targets it, or `uncovered: <reason>` and how it will be checked instead. Show the owner this list
with the test plan, and again with the result.

A passing case proves only what its arms rule out. Take the first line that matches:

| The case passes with the full plugin, and... | It is |
|---|---|
| fails with that rule alone removed | evidence for the rule |
| passes without the plugin | a regression check, not evidence |
| fails without it, but the passing runs never called the skill | evidence for the description only |
| fails without it, with the skill called (or the `CLAUDE.md` or hook text in the session) | evidence for the whole text, not for one rule |

- **Rule-removed arm:** required before calling a case evidence for one rule, optional otherwise.
  It adds to the baseline of step 2 below, which must still fail for an A/B test of the change.
- **Build it** with one `bench-rules.py edit` per place that states the rule (table row,
  example, red flag, rationalization), then `diff` against the full arm. One statement left behind
  keeps the rule in the arm.
- **Still passes with the rule removed** -> the rule stays `uncovered`: write a case that needs it,
  or record that none was found.
- **Skill not called in a pilot** -> have the prompt ask for it by name, worded the same in the full
  and rule-removed arms. The no-plugin arm keeps the original prompt: say so with the result.
  Whether the skill loads by itself is a separate trigger test.
- **The skill's own example is the case's situation** -> change the case: a pass may copy the
  example.

## A/B test plan

Run the steps in this order:

1. **Review the wording first**, then test the reviewed version. Testing a draft wastes the run.
2. **Build the arms.** Treatment: the plugin or fixture carrying the changed rule. Baseline:
   the same without it (`claude plugin eval` adds a no-plugin arm by itself), or the previous
   version run as a second target.
3. **Isolate the arms.** Each arm loads only its own instructions: no ancestor `CLAUDE.md`, no
   parent session context. A subagent spawned from the session under test inherits it and is
   not an arm.
4. **Pilot before the full run.** One run per arm, including an arm built after the first pilot
   (a rebuilt treatment, a second model): it gets its own pilot before its full run. The baseline must show the failure the change
   targets at least once in two runs, or the eval cannot show a difference: fix the eval.
   The treatment pilot must show the rule loaded. Read each pilot reply in full, in the trace
   `preflight` keeps (it prints the path and only the reply's last lines), and the files the run
   made, in `files/` beside it. Anything they cite that the case did not give (a budget, a path, a
   tool denial, a later result) is a leak from the setup: fix the eval before the full run.
   A rule or skill other than the tested one that fired, or shaped the reply, is a fixture fault:
   change the fixture, then pilot again. One pilot unlocks the arm's other cases, with a warning:
   pilot each case whose fixture or grader is new.
5. **Run** with `bench-rules.py run`, never `claude plugin eval` typed by hand: that skips
   every check below, and this plugin's hook blocks it (cases in the tested plugin's
   `evals/`; see
   `claude plugin eval --help` for the case format). Set `--max-cost-usd` for a paid run.
   Before launching, state the number of agent runs and that they share the session's rate
   limit (each runs on your own credential): the owner decides whether to launch from a fresh
   session. Give that announced number to `run` as `--expect-runs` (cases x runs x arms).
   - `run` refuses the number -> find which cases or arms you did not mean to launch. Never copy
     its count into the flag without telling the owner the new number.
   - Several cases -> one `--case` glob (`'top-*'`): only `*` and `?` are wildcards.
   - `run` reports fewer runs than expected -> give the partial count with any score.

   Before explaining a failed run, read its trace: `trace` in its `<name>.runs.jsonl` row.

   `run` lists each FAIL of the judge, those with split votes (two to one) first -> read the reply before counting
   that FAIL, in every arm. A wrong FAIL in the baseline makes the rule look better than it is.
6. **Record** the measure, the result and the cost in the commit message, and in the rule's
   ledger row if the repository has a rule ledger.

## Scripts

`scripts/bench-rules.py` (Python 3, stdlib only; `scan` calls Betterleaks) runs steps 2-6 with `claude plugin eval`,
for a `CLAUDE.md` rule or a skill. `plugin eval` never loads a `CLAUDE.md`, so an arm is a plugin
dir whose `SessionStart` hook prints that arm's `CLAUDE.md`.

| Step | Command | Refuses |
|---|---|---|
| 2 | `bench-rules.py edit FILE OLD NEW`: derive the treatment text from the baseline | OLD matching 0 or 2+ times |
| 2 | `bench-rules.py build --out arms/<name> --claude-md FILE --skills DIR --evals DIR`: copies the skills without their own `evals/` | an existing `--out` |
| 3 | `bench-rules.py diff arms/<a> arms/<b> <path>...` | identical arms; any difference outside the named paths |
| 4 | `bench-rules.py preflight arms/<name> <case> <case flags>`: free checks, then a 1-run pilot; keeps its result and trace, also when the pilot is stopped or a check on it fails; a success writes the receipt `run` needs | Bash granted without `bwrap`/`socat`; a red scaffold or `check.sh`; a load warning; the arm's `CLAUDE.md` or a skill missing from the session; foreign memory; a pilot that hit `Read-only file system`; a permission denial; a name that is not exactly one case; a traces dir inside the repository under test. Warns on a call to an ungranted tool |
| 5 | `bench-rules.py run arms/<name> <batch>/<name>.json <case flags> --runs N --expect-runs TOTAL --max-cost-usd X`: prints the pilot's trace path before launching; also writes `<name>.runs.jsonl` (model, skills, tools, files written, denials, ungranted calls, FAILs of the judge and kept trace per run), then lists those FAILs | an existing result file; no cost cap; a count other than TOTAL; a repeated `--case`, or one matching no case; `--tag`, `--eval-dir` or a manifest evals dir (not countable); an arm with no successful pilot since its last edit, under the same model, tool grants and scaffold; a case whose last pilot failed; a traces dir inside the repository under test. Warns when the pilot ran on another Claude Code version. Reports a gap between TOTAL and the result. Stopped -> gives `claude` 10 s to write its result, then ends it; traces of runs without a result go under `no-result/` or `not-in-result/` |
| 4-6 | `bench-rules.py scan DIR`: looks for secrets with [Betterleaks](https://github.com/betterleaks/betterleaks) (`pip install betterleaks-cli`), offline; prints where, never the value. `preflight` and `run` do it on what they keep, and only warn | a possible secret; Betterleaks missing, a file it cannot read, or a scan that did not finish |
| 6 | `bench-rules.py compare <batch>/compare.md <batch>/<a>.json <batch>/<b>.json` | an existing table; a case missing from an arm; arms whose graders (names or texts) or `--ablation` mode differ: run both arms again with the same graders and mode. Warns when a result does not store the grader texts. Warns, without refusing, when the arms ran on different models (the gap then includes the effect of the model) or when it cannot tell. The last table gives each arm's split judge votes, model and Claude Code version; `(requested)` marks a model asked for but not read in a trace |

- Run every arm with the same case flags, model and runs. `bench-rules.py` self-tests at no
  cost, from the repo root: `python3 -m unittest discover -s
  plugins/bench-rules/skills/bench-rules/scripts`.
- `preflight` and `run` keep traces in `--traces DIR`, else `$BENCH_RULES_TRACES`, else
  `~/.cache/claude-eval-traces`; the script's `--help` gives the layout.
  - Machine that does not last (cloud session) -> a clone of a separate, private traces repository,
    committed before the session ends with `git add -f`: a `.gitignore` in a run's `files/` would
    hide files from it. A run's `.git` is kept as `dot-git`.
  - Before committing traces -> `bench-rules.py scan DIR` must pass. A possible secret -> read the
    place it names and tell the owner, without copying the value: a real one is replaced where it was
    issued, then removed from the traces.
  - `scan` covers the traces, the results and the kept files, with the git history of each run
    (`dot-git`). A pass is not a proof. It misses, among others: a password quoted in a sentence
    ("the password is ..."), a readable password in an `api_key` field or a lowercase variable, text
    not in UTF-8, a broken archive, what Betterleaks skips (images, lock files, `node_modules`), and
    the history of the traces repository itself. Files named like credentials are never kept.
- A tool without an `--allow-tools` grant is removed, not denied: the call fails as "No such
  tool available". Read the "ungranted tool" column of the comparison before trusting a score.
- `scripts/check-eval-launch.py` is the hook that blocks a paid `claude plugin eval` typed by hand.
  `--help`, `init` and `--max-cost-usd 0` pass; its header lists what it misses.
- The script does not check graders: before the full run, judge each new or changed grader by hand
  on one reply known to pass and one known to fail.
- A hook-injected `CLAUDE.md` reproduced one arm of a known Haiku trigger test (19/30 vs 20/30)
  and fell short on the other (17/30 vs 23/30). For a gap of a few runs, raise `--runs`.
  Testing the framing of a real `CLAUDE.md` itself needs headless `claude -p` instead.

## Common Mistakes

| Mistake | Fix |
|---|---|
| "Looks clearer" as evidence | Name the observable effect, or A/B test |
| Both arms see the change (inherited context) | Run each arm headless from its own fixture |
| With-without pass read as proof of one rule | Remove that rule alone and rerun its case |
| Baseline never fails | The eval does not measure the change: fix it before scoring |
| Result kept only in the chat | Commit message, plus the rule's ledger row if there is one |
| Testing before review | Review, then test the reviewed text |
| Trigger prompt ambiguous while an always-on rule asks to interview | Make the prompt unambiguous, unless the interview is what is tested |
| "Must not fire" set ignores skills every arm shares | Derive each case's allowed skills from the rules all arms keep |
| Arm built by regex or by hand | `bench-rules.py edit`, then `bench-rules.py diff` |

See [`METHOD.md`](https://github.com/NormandErwan/claude-casebook/blob/main/METHOD.md) for why each step exists.
