# Does the moment of a run change a model's score?

Question asked before the [test of runs launched together](../evidence/2026-12-31-runs-launched-together/README.md): how long does an effect of the moment last, and how far apart should two launches be?

**Answer: one study measures daily and weekly cycles, on another model. Nothing found measures an effect over minutes.** So no source supports a 30-minute wait between launches. Launching the two versions
side by side removes most of the question. Comparing with runs from another hour or day does not.

## What the sources say

| Source | What was measured | Result |
|---|---|---|
| [Tschisgale and Wulff, 2026](https://arxiv.org/html/2602.15889) | GPT-4o, one physics question, 10 calls every 3 hours for about 3 months | Daily rhythm modulated by a weekly one. It explains about 20 % of the variance of the 10-call means. Peak to trough: 0.139 on a score from 0 to 1. No long-term drift |
| [Anthropic, infrastructure noise](https://www.anthropic.com/engineering/infrastructure-noise) | Agentic coding evals | Pass rates "fluctuate with time of day", an observation described as anecdotal: "We have not formally quantified this effect." Advises runs at several times and on several days |
| [Anthropic, postmortem of September 2025](https://www.anthropic.com/engineering/a-postmortem-of-three-recent-issues) | Three infrastructure bugs | Quality is never reduced "due to demand, time of day, or server load". But bugs lasted days to weeks, one hit 16 % of Sonnet 4 requests in its worst hour, and routing was "sticky": follow-ups tended to reach the same faulty server |
| [Thinking Machines, 2025](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/) | Same request 1,000 times at temperature 0, on an open model | Server load changes the batch size, and so the text. No effect on quality is measured |
| [GardenBench, 2026](https://arxiv.org/html/2610.23866) | 16 models, once a day for two weeks | Scores "fluctuate slightly from day to day". Whether this exceeds luck is not tested |

## What it means for the bench

- **Launches minutes apart see almost the same point of a daily cycle.** To observe that cycle, launches must be spread over a day, and over a week for the weekly one.
- **An incident is the other known cause.** It can start at any time and last from hours to weeks.
- **Comparing with an older series is the exposed case.** Its runs may sit at another point of the cycle, or on the other side of an incident.

## Limits

- The only measured cycle comes from one question, one model and another provider. Its sampling every 3 hours cannot show a shorter effect, and it does not report how long two close moments stay alike.
- The sources were read through an agent's report on 2026-12-31. For GardenBench, the results come from a summary, not from the full text.
