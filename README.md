# claude-casebook

[![validate](https://github.com/NormandErwan/claude-casebook/actions/workflows/validate.yml/badge.svg)](https://github.com/NormandErwan/claude-casebook/actions/workflows/validate.yml)

Claude Code plugins that keep your `CLAUDE.md`, skills and hooks short and trustworthy. Every
rule cites the incident that justified it, and any change to a rule that runs in every session
is A/B tested before it merges.

## Why

Rules you give Claude pile up. A month later nobody remembers why half of them exist, some
never fire, and two say the same thing in different words. Each one also costs context in every
session: research finds that context files raise agent cost by over 20% without improving task
success in general ([Gloaguen et al., 2026](https://arxiv.org/abs/2602.11988)). A rule has to
earn its place.

## What you get

| Plugin | What it does for you |
|---|---|
| `casebook` | Claude files its own failures as one-line rows while it works, and records why each rule exists. A failure that comes back goes to root-cause analysis instead of becoming one more rule. A `SessionStart` hook keeps this active. See [`METHOD.md`](METHOD.md). |
| `write-skill` | Write a skill test-first: see the agent fail without it, then write it, then A/B test it and tune when it triggers |
| `write-hook` | Write hooks whose output actually reaches the model, without a `Stop` hook that keeps restarting the turn |
| `find-cause` | Trace a failure that keeps coming back to the decision that allowed it, then check the fix against evidence named in advance |
| `prevent-drift` | Keep each fact in one file; find copies that have already drifted apart |
| `backlog` | Claude files deferred work as short handoffs a fresh session can start from, in a root `BACKLOG.md`, a `backlog/` folder (one file per plan or task) or the issue tracker you name, and deletes each task once its PR lands. The first use asks a few questions and records your choices in `BACKLOG.md` |
| `write-prompt` | Write `CLAUDE.md` rules, hook messages, subagent and API prompts with only what Claude skips on its own: exact output schemas, worked examples, one item per condition |

## A/B test a `CLAUDE.md` rule or a skill

`claude plugin eval` isolates every run, grades it and records its cost, but it never loads a
`CLAUDE.md` and only compares a plugin with no plugin. `ab-test-instructions` ships
`ab-test-instructions.py` to fill the gap: each arm becomes a plugin whose `SessionStart` hook
prints that arm's `CLAUDE.md`, next to the skills under test.

```bash
T="python3 plugins/ab-test-instructions/skills/ab-test-instructions/scripts/ab-test-instructions.py"
cp old.md new.md && $T edit new.md "- old rule" "- new rule"   # one checked edit
$T build --out arms/old --claude-md old.md --skills skills/ --evals evals/
$T build --out arms/new --claude-md new.md --skills skills/ --evals evals/
$T diff arms/old arms/new hooks/claude-md.txt    # arms differ only there
$T preflight arms/old case-1 --model claude-haiku-5-5 --scaffold
$T preflight arms/new case-1 --model claude-haiku-5-5 --scaffold   # free checks + 1-run pilot
$T run arms/old out/old.json --model claude-haiku-5-5 --scaffold --case case-1 --runs 3 --expect-runs 3 --max-cost-usd 2
$T run arms/new out/new.json --model claude-haiku-5-5 --scaffold --case case-1 --runs 3 --expect-runs 3 --max-cost-usd 2
$T compare out/compare.md out/old.json out/new.json   # passes/runs per case and arm
```

A case that grants Bash runs it under the OS sandbox, which needs `bubblewrap` and `socat`;
`preflight` refuses the case without them. In a cloud environment, put
`apt-get update && apt-get install -y bubblewrap socat` in its setup script.

`plugin eval` roots each run in `$TMPDIR`, but its sandbox denies writes under `/tmp`: with
`TMPDIR=/tmp` (the Linux default) every Bash write fails with `Read-only file system`
([anthropics/claude-code#104631](https://github.com/anthropics/claude-code/issues/104631)).
`preflight` and `run` move `TMPDIR` to `~/.cache/claude-eval-tmp` (or `$AB_TEST_INSTRUCTIONS_TMPDIR`)
in that case. When you call `claude plugin eval` directly, set a `TMPDIR` outside `/tmp` yourself.

Each subcommand refuses a known way to waste a run: an edit that matches twice, arms that differ
elsewhere, a tool not granted, a red fixture, a rule that never reached the session, a result
overwritten, two results scored by different graders. First use: two `backlog` versions on 15 trigger cases, 90 Haiku runs in about five
minutes, $0.42, every check passed before the first scored run. Details and limits: the skill's
"Scripts" section.

## How it differs

Other projects also learn from Claude's mistakes. They turn a mistake into a rule right away;
casebook asks for a logged case before a rule, and a test before a rule change.

| Project | How it learns | What casebook adds |
|---|---|---|
| [aviadr1/claude-meta](https://github.com/aviadr1/claude-meta) | A reflection prompt turns each mistake into a `CLAUDE.md` rule | A ledger that links each rule to its incident; recurrences get root-cause analysis instead of a new rule |
| [NeoLabHQ/context-engineering-kit](https://github.com/NeoLabHQ/context-engineering-kit) `reflexion` | `/memorize` curates reflections into `CLAUDE.md` (the [ACE](https://arxiv.org/abs/2510.04618) method) | The same, with a test before merging any change to an always-on rule |
| [affaan-m/ECC](https://github.com/affaan-m/ECC) | Hooks observe sessions and record "instincts" with a confidence score | Readable ledgers you review and commit, rather than automatic recording |
| [alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills) | Skills evolve every night from sessions, behind a gate | Each change cites a case, and changes to always-on rules are measured with an A/B test |

## Built on

| Source | What we reuse |
|---|---|
| [obra/superpowers](https://github.com/obra/superpowers) (MIT) | `writing-skills` is the base of `write-skill`. Its rule "no skill without a failing test first" became the method's "no rule without a case" and its baseline-first A/B tests. Its `persuasion-principles.md` ships unchanged in `write-prompt` |
| [wshobson/agents](https://github.com/wshobson/agents) (MIT) | Three quoted lines of `prompt-engineering-patterns` in `write-prompt` |
| [anthropics/skills](https://github.com/anthropics/skills) `skill-creator` (Apache-2.0) | Eval scripts, grader agents and viewer, bundled in `write-skill` |
| [mattpocock/skills](https://github.com/mattpocock/skills) (MIT) | The glossary bundled in `write-skill`; `find-cause` calls `grilling` when a problem is too vague to write down |
| [NeoLabHQ/context-engineering-kit](https://github.com/NeoLabHQ/context-engineering-kit) (GPL-3.0) | Its `kaizen` plugin inspired `find-cause`, which was rewritten from the public methods (A3, 5 whys, fishbone, PDCA): no code or text was copied. `write-prompt` started as a fork of its `prompt-engineering` skill and was rebuilt in 2.0.0 without its text |
| Research and engineering practice | Reflexion, ExpeL, ACE, studies on instruction load and context files, blameless postmortems, ADRs: see [`METHOD.md`](METHOD.md#where-it-comes-from) |

Per-file details: each skill's `SOURCES.md` and `LICENSES/`.

## Install

The marketplace lists a plugin only once its evals pass. Listed so far: `write-prompt`.

```
/plugin install write-prompt --marketplace NormandErwan/claude-casebook
```

On Claude Code before 2.1.275, add the marketplace first:
`/plugin marketplace add NormandErwan/claude-casebook`, then `/plugin install write-prompt@claude-casebook`.

The other plugins are not listed yet:

- One skill: `npx skills add NormandErwan/claude-casebook -s write-skill -a claude-code`
  (with the [`skills`](https://github.com/vercel-labs/skills) installer)
- A whole plugin, hook included, from a clone: `claude --plugin-dir plugins/casebook`

## Licence

BSD 3-Clause ([`LICENSE`](LICENSE)), except the third-party files `write-skill` bundles under MIT
and Apache-2.0. Rules for changing this repository: [`CLAUDE.md`](CLAUDE.md).
