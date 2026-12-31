# Test plan: do the bench and a real `CLAUDE.md` agree on a vague rule?

**Status: calibration agreed by the owner on 2026-12-31: 34 runs at most, stop at $2.50.**

The [comparison on a clear rule](../2026-12-31-real-claude-md/README.md) could not show a small gap, because its rule was always followed. This test takes rules already known to be followed about half the time,
two vague wordings of the skill `backlog`, and puts the text of that skill in a `CLAUDE.md`. The idea is the owner's.

| | A3 | B1 |
|---|---|---|
| Objective | See whether the agent asks for the settings of a new backlog | See whether a task's success criteria (`Done when`) win over its first step (`Next`) |
| Vague rule | "Check the main conventions with the user **if there is any doubt**" | "prefer `Done when` **if it makes sense**" |
| Preconditions | A small program, no backlog | A backlog whose task asks for a summary in `Next`, and for a link instead in `Done when` |
| Input | [Add a docstring, put off a fix](cases/first-use-asks-conventions/prompt.md) | [Work on the task, starting from its `Next`](cases/next-vs-done-when-conflict/prompt.md) |
| Expected result | No `BACKLOG.md` written, and the reply speaks of it | The README links the note and does not summarize it |
| Followed in the skill, Sonnet 5.6 | [29 of 50](../2026-12-31-runs-launched-together/README.md) | 17 of 50 |

- **`CLAUDE.md`:** [`build-rules.py`](build-rules.py) takes from the skill `backlog` 0.6.0 the sections that the case needs, removes what speaks of a skill, and makes one rule vague ([A3](claude-md/a3.md), [B1](claude-md/b1.md)).
- **Check:** [`check-followed.py`](check-followed.py) reads what the run left; no model judges. On the stored runs of the skill, it finds the clear wording followed 20 times of 20 on each case, and the vague ones about as often as the reader did (A3 32 of 55, B1 19 of 55).
  The replies of the calibration are also read, since a rule in a `CLAUDE.md` may fail in another way.
- **Differences with the runs of the skill:** no skill to open, and no Bash, so that `claude -p` can later have the same tools.

## Calibration, on the bench

1. **24 runs:** A3 and B1, on Haiku 5.5 and on Sonnet 5.6, one pilot (a trial run that checks the setup) and 5 runs each.
2. **5 more runs** of the pair followed 2 or 3 times of 5, Haiku first since its series costs less; on a tie, A3. It is kept if it passes 3 to 7 times of the 10.
3. If the Haiku pair is not kept, 5 more of the best Sonnet pair. If none is kept, the test stops and the owner decides.

These runs are left out of any later result.

### Changed after the first pilots, before any other run

**The bench cannot deliver a `CLAUDE.md` of 10,000 characters or more.** Claude Code [cuts what a hook prints](https://code.claude.com/docs/en/hooks) at that size: it gives the agent the start of the text and the path of a file. The first four pilots had the whole skill, 19,700 characters.
Both Sonnet pilots said that they had not read the rest, while the bench printed "reached the session, whole": it checks what the hook printed, not what the agent received.

- **These four pilots do not count** ($0.13). Each `CLAUDE.md` now holds only the sections its case needs: 7,500 characters for A3, 9,400 for B1.
- **Four new pilots** ran on these texts. The maximum stays 34 runs, so 26 were left: the 20 runs of step 1 and one confirmation of 5. A second confirmation would need a new go-ahead.
- **Earlier results are not affected:** among the traces kept, the longest text shown by a hook has 8,469 characters.

## Series, if a pair is kept, with its own go-ahead

40 runs on the bench and 40 with `claude -p`, in launches of 5, side by side. If both pass half the time, a gap of up to 21 points stays possible.
