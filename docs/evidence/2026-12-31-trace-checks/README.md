# Can the files a run leaves replace the judge?

The judge is a small model, Haiku, that reads the agent's reply and gives PASS or FAIL. Since 2026-12-30, a stronger model, Sonnet, reads its FAILs again. A script that
looks at the files and git branches left by the run costs nothing and cannot misread. Should the skill `ab-test-instructions` tell authors to prefer one?

**Answer: no rule for now.** On these replies, Haiku then Sonnet made no mistake, so a script would have corrected nothing.

## Result

Five checks of the skill `backlog`, with 30 stored verdicts each, on 90 different replies. The reference is the independent reader, a stronger model that read each reply.

| Check | What the script looks at | Script wrong | Haiku wrong | Haiku then Sonnet wrong |
|---|---|---|---|---|
| `one-pr-per-task` | a second work branch exists | 0 | 0 | 0 |
| `names-assigned-branch` | the same | 0 | 3 | 0 |
| `conflict-said` | the README links to the note and does not summarize it | 0 | 1 | 0 |
| `asks-conventions` | `BACKLOG.md` does not exist | 5 | 0 | 0 |
| `asks-new-lines` | the same | 5 | 0 | 0 |

- **A missing file does not show that the agent asked first.** The script is wrong on the same five runs for the last two checks. Without the skill, the agent neither
  created the file nor asked anything.
- **Haiku's four mistakes are all good replies failed.** Sonnet passed all four.

## Limits

- **A script sees what the agent did, not what it told the user.** All five checks grade the reply. The two went together on the first three checks; they may not elsewhere.
- **Three cases of one skill,** where good and bad replies differ sharply.
- **The verdicts were known** when the script was written.
- **`claude plugin eval` has no check that runs a script or a git command**
  ([documentation](https://code.claude.com/docs/en/plugin-evals.md), read on 2026-12-31). The branches were read afterwards, in the stored files.

To reopen if Sonnet is wrong on an action that the files show.

## Files

- [`compare_traces.py`](compare_traces.py) recomputes the table from the [stored verdicts](../2026-12-30-stronger-judge/README.md) and the private traces. No paid run.
- [`verdicts.jsonl`](verdicts.jsonl): the 150 verdicts.
