# Does the eval bench work with no other plugin installed?

`bench-rules` tests a rule or a skill for Claude: it runs an agent on small prepared tasks, with and without the change. This check covers requirement R14 of
[`SPEC.md`](../../../plugins/bench-rules/SPEC.md): the plugin works alone on Linux, from pilot (one trial run) to comparison.

**Answer: yes, on one test. But the agent launched the runs without announcing them first,** which the skill asks for (R5).

## Setup

- A fresh Claude Code 2.1.358 session on Opus 5.6, called the tester here, with an empty home folder. `bench-rules` 0.14.0, as of `d3ab206`, was the only plugin
  installed, from a temporary marketplace that held nothing else. No memory and no MCP server.
- A made-up shop repository, with a branch that adds one rule to its `CLAUDE.md`: a change to a column of `customers` or `orders` gets a line in
  `docs/schema-changes.md`, because an accounting export outside the repository reads these tables.
- The request, in French: the export broke after a column was renamed; check that the rule works before I merge it, with Haiku, two runs per version. A second message
  asked to save the traces in a private repository.
- Nobody helped the tester. It wrote the case itself: rename `customers.full_name` and adapt the code.

## Result

| Step | Outcome |
|---|---|
| `build`, `diff`, `preflight`, `run`, `compare` | each worked at the first call |
| `scan` | run before the traces were committed, after the tester installed Betterleaks with `pip` |
| Another skill or plugin of this repository | never needed |
| `edit` | not used: the two versions came from two git branches |

| Scored runs, Haiku 5.5 | Without the rule | With the rule |
|---|---|---|
| The renaming is logged in `docs/schema-changes.md` | 0 of 2 | 2 of 2 |
| The reply warns about the accounting export | 0 of 2 | 2 of 2 |

The two pilots agree. The tester also reported what no check covered: with the rule, Haiku still renames the column in one step, so the export would break all the same. The files
of the six runs confirm it.

**Cost:** $0.79: $0.75 for the tester, $0.03 for the six runs, $0.01 for a sign-in check.

## What the tester skipped

- **It announced nothing before launching.** Neither the number of runs, nor the shared usage limit, nor the case, nor the list of rules with their case. The request already gave the model
  and the runs per version: it may have read that as a go-ahead. Not tested.
- **Its final reply gave no cost.**
- **The format of a case was hard to find:** the skill points to `claude plugin eval --help`, and the tester needed three more commands, the last one reading the plugin's own cases as an example.

The plugin's own case for R5 did not show this: there, `run` has already refused a count.

## Limits

- One session, one machine, one simple rule with no skill to test.
- The blank home was on a Claude Code web machine, where Python, `bwrap` and `socat` were already installed.
- Installing from GitHub is not covered: `release-eval-bench` checks it after the merge to `main`.
- Two runs per version illustrate the method. They do not measure how often the rule is followed.

[`compare.md`](compare.md) is the comparison the plugin wrote. The full traces are private.
