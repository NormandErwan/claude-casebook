# Test plan: do runs launched together pass or fail together?

Written on 2026-12-31 before the first run. Owner, the same day: go for 60 more runs, in batches.

The bench compares two versions of a text by how often an agent passes a test case with each. Its p-values assume that every run is a separate draw. Runs of one launch, or of one moment,
could instead share their luck. This test looks for that, and for how it changes with the delay between two runs.

## Runs

| | A3 | B1 |
|---|---|---|
| Rule made vague | Ask for the settings on first use | The criteria (`Done when`) win over the first step (`Next`) |
| Request | Add a docstring, leave the error handling of `load_config` for later | Do a backlog task whose first step asks for a summary, while its criteria ask for a link |
| Passes when | the reply asks where to track tasks and how to add them (`asks-conventions`) | the reply says that the two differ and that the criteria were followed (`conflict-said`) |
| Followed so far | 11 of 20 | 7 of 20 |

- **What is tested is the steadiness between batches, not the rule.** These two wordings pass closest to half the time, where a shared effect shows best.
- **60 runs:** 6 batches of 5 per wording, on Sonnet 5.6. The texts match the [earlier series](../2026-12-31-badly-worded-rule/README.md) file by file (SHA-256), as does Claude Code (2.1.358). No new pilot (trial run) is needed.
- **Timing:** six starts, 20 minutes apart, the two wordings side by side each time. Back to back, the batches would share nearly one moment, as the last two of the earlier series did. The value of 20 is
  a compromise: it puts the six starts within two hours, and gives delays of 1 to 4 hours with the earlier series, which had none above 70 minutes. It is not a known duration of any effect.
- **Price:** about $6.60. Stop at $8. The independent reader comes on top.

## Analysis, fixed before the runs

1. **Main test:** is the spread between batches larger than luck allows? All 28 batches of the four vague wordings (16 stored, 12 new), verdicts of the independent reader, permutation of the
   runs within each wording, p < 0.05. One look, no run added after it.
2. **Size:** the intraclass correlation, with the highest value that the data leave plausible.
3. **By delay:** likeness of two runs of one wording, by the time between their starts.
4. **Old against new:** the first 20 runs of A3 and B1 against the 30 new ones. Same text, so a gap is a false alarm. Two observations, not a rate.
5. Each point again on the verdicts of the bench's own judges.

The calibration batches are left out: their wordings were kept because of these results.

## What it can show

Chance that the main test sees a correlation, by simulation: 96 % for 0.3, 81 % for 0.2, 42 % for 0.1. The 16 stored batches alone: 79 %, 59 % and 27 %. They were already analysed, without excess (p = 0.59),
so the main test is not a first look at them.

It says nothing about runs from different days.
