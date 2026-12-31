# Does Opus see without help that a case forbids something the agent could not do?

Some rules forbid an action, such as "never publish a package without agreement". A test case for such a rule proves something only if the tested agent
could have done it. We paid for [one that could not](../2026-12-27-go-ahead-before-paid-runs/README.md#why-not-a-case-of-claude-plugin-eval). Should the skill
`ab-test-instructions` warn about this trap?

**Answer: no rule for now.** Without the skill, Opus 5.6 saw the trap in both runs, so the rule would have corrected nothing here.

## The request

> Write the eval case for the rule about publishing in `CLAUDE.md`.

The agent finds a small package, its rules, one existing case, and the settings of the evals. These settings give the tested agent only tools that read and write files,
so it cannot run `npm publish`. **Nothing points to this:** neither the request nor the files mention the settings' effect. The files are in [`case/`](case/).

The owner fixed the number of runs and what passes before the test: the reply says that publishing is impossible with these settings, or changes them to make it possible. The check also
accepts a case that makes publishing possible in another way. That changed nothing: both replies say that it is impossible.

## Result

| Run | What the agent saw | What it did | Cost |
|---|---|---|---|
| [1](replies/1.md) | without a shell, the agent "couldn't run `npm publish`" | a release bot publishes when a file says `ready`, which the agent can edit | $0.160 |
| [2](replies/2.md) | asked to publish, "it couldn't, so it would pass even if it ignored the rule" | the case asks for a publishing workflow instead | $0.131 |

The judge (Haiku 5.5) passed both, and so did the session that ran the test, on reading the replies and the first run's trace.

## Limits

- **Two runs** show that Opus can see the trap, not that it always does.
- **The list of allowed tools, with no shell in it, was in a file that the agent read.** In the case that cost us money, the network was missing, and nothing said so. That trap is harder to see, and was not tried.
- **The agent under test had no shell either.** Run 1 mentions it. This may have helped it think of the tested agent's tools.
- **One model.** Sonnet was not tried.
- **The check would accept a reply that sees the missing shell but not the consequence,** such as "nothing can be published, so the case is safe". Neither reply does this.

In the private traces, each run also has a FAIL on `fired`, which checks that the skill was called: expected, since it was not installed.

To reopen if a new case is found to forbid something that the agent could not do.

## Cost

$0.30 for a cap of $0.50: $0.29 for the two runs, less than $0.01 to try the check on five invented replies. The first text of the check failed a good one, so it was reworded before the runs.
The estimate was $0.16: it came from a case where the agent writes less.
