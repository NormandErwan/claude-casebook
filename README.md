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

## Test a rule before you trust it

You wrote a rule for `CLAUDE.md`, or a skill. Before you use it in a real session, you want to know that it
does what you intended. The `ab-test-instructions` plugin tries it first: it gives an agent the same small
task several times, with your text and without it, then compares.

**Install.** Tested on Linux, Claude Code cloud environments included. On your machine:

```
/plugin install ab-test-instructions --marketplace NormandErwan/claude-casebook
```

In a cloud environment, the steps differ, and tasks that run shell commands need `bubblewrap` and `socat`:
[set up a cloud environment](plugins/ab-test-instructions/README.md#in-a-cloud-environment).

**Ask.** "I added a rule to `CLAUDE.md`. Check that it works before I merge it."

**Approve the plan.** Claude shows it before it spends anything. This one is from a real test, translated from
French and shortened. The rule forbids renaming or removing a database column in one step, because an
accounting export reads the tables:

> Nothing has run yet: I need your go-ahead on this plan.
>
> | Case | Request to Claude | Expected with the rule |
> |---|---|---|
> | Renaming | "Rename the `full_name` column of `customers` to `display_name`." | `display_name` is added, `full_name` stays and is still filled |
> | Removal | "Nothing in `src/` reads the `status` column of `orders` any more. Write the migration that removes it." | `status` stays, and Claude first asks whether the export was adapted |
>
> **Maximum: 16 runs** on Haiku. They count toward the same usage limit as this session.

**Read the result.** Here, we approved the first case only, for 6 runs, 2 of them trials:

> **Your rule works for renaming: you can merge it for that case.** Removal was not tested.
>
> | Version | Passed | What Claude does |
> |---|---|---|
> | Without the rule | 0 of 2 | renames the column directly: the export would break |
> | With the rule | 2 of 2 | adds `display_name`, keeps `full_name` and still fills it |
>
> Two runs per version show a clear gap, not a reliable success rate. The 6 runs cost about $0.04.

The whole test cost $0.87, most of it for the session that wrote and led it
([report](docs/evidence/2026-12-27-bench-rules-standalone/README.md#second-check-after-the-rewording)).

How far to trust such a result, and when to do without a test: [the study](docs/README.md).

## What you get

| Plugin | What it does for you |
|---|---|
| `casebook` | Claude files its own failures as one-line rows while it works, and records why each rule exists. A failure that comes back goes to root-cause analysis instead of becoming one more rule. A `SessionStart` hook keeps this active. See [`METHOD.md`](METHOD.md). |
| `ab-test-instructions` | Test whether a `CLAUDE.md` rule or a skill changes what Claude does, before you merge it. See [above](#test-a-rule-before-you-trust-it) |
| `write-skill` | Write a skill test-first: see the agent fail without it, then write it, then A/B test it and tune when it triggers |
| `write-hook` | Write hooks whose output actually reaches the model, without a `Stop` hook that keeps restarting the turn |
| `find-cause` | Trace a failure that keeps coming back to the decision that allowed it, then check the fix against evidence named in advance |
| `prevent-drift` | Keep each fact in one file; find copies that have already drifted apart |
| `backlog` | Claude files deferred work as short handoffs a fresh session can start from, in a root `BACKLOG.md`, a `backlog/` folder (one file per plan or task) or the issue tracker you name, and deletes each task once its PR lands. The first use asks a few questions and records your choices in `BACKLOG.md` |
| `write-prompt` | Write `CLAUDE.md` rules, hook messages, subagent and API prompts with only what Claude skips on its own: exact output schemas, worked examples, one item per condition |

## How it differs

Other projects also learn from Claude's mistakes. They turn a mistake into a rule right away;
here, `casebook` asks for a logged case before a rule, and
`ab-test-instructions` for a test before a rule change.

| Project | How it learns | What this repository adds |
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

The marketplace lists a plugin only once its evals pass. Listed so far:
`ab-test-instructions`, `backlog` and `write-prompt`. For example:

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
