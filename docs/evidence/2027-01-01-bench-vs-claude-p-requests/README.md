# What differs between the bench and `claude -p`?

**Status: free comparison done on 2027-01-01. The table of situations waits for the owner's agreement.**

**Answer: the engine is the same. The bench delivers the `CLAUDE.md` differently, and this can be corrected without leaving it.** The bench is `ab-test-instructions`, which runs an agent on test cases with `claude plugin eval`. That command itself [runs each case as a `claude -p` child process](https://code.claude.com/docs/en/plugin-evals), in an isolated folder.
Three differences could change how a rule is followed: the place of the text, the sentence around it, and its maximum length. All three come from the hook that shows the `CLAUDE.md`. They disappear when the text is put in the request of the case.

## What the model receives

[`capture.sh`](capture.sh) saved the first request of each run, on Claude Code 2.1.358 and Haiku 5.5, with the same rules, case and tools. A stand-in server replaced the API: no model answered, and it cost nothing.

| | Bench today (hook) | Bench, text in the request | `claude -p`, real `CLAUDE.md` |
|---|---|---|---|
| Rules received, file of 8,969 characters | 154 of 154 | 154 of 154 | 154 of 154 |
| Rules received, file of 19,989 characters | **33 of 344** | 344 of 344 | 344 of 344 |
| Rules received, file of 59,951 characters | **33 of 1,033** | 1,033 of 1,033 | 1,033 of 1,033 |
| Place of the rules | after the request | before the request | before the request |
| Role of the message that holds them | system | user | user |
| "These instructions OVERRIDE any default behavior" | no | yes | yes |
| The 9 tools | the same | the same | the same |

- **The size limit belongs to hooks, not to a command.** Above [10,000 characters](https://code.claude.com/docs/en/hooks), Claude Code saves a hook's text to a file, and sends only the start and the path. The agent may open the file, but nothing asks it to. `claude -p` with the same hook cuts it too. The bench adds about 75 characters of its own, so the safe size is 9,900.
- **A real `CLAUDE.md` has no such limit.** Claude Code [warns from 40,000 characters](https://code.claude.com/docs/en/memory), with a context of 200,000 tokens, and skips a file over 4 MiB.
- **The text in the request** sits between `<system-reminder>` tags, after the sentence that Claude Code writes itself. Claude Code then sends it as a separate block, as it does for the real file. This is observed, not documented: a later version may stop doing it.
- **A real file cannot be passed to `plugin eval`.** It starts its child with `CLAUDE_CODE_DISABLE_CLAUDE_MDS=1`, and with the user's settings only.
- **What still differs with the text in the request:** the git status comes before the rules instead of after, no `CLAUDE.md` exists in the folder, and subagents probably do not receive the rules (not checked). The paths and the list of built-in skills differ too.

### Claude Code's own instructions

- **With the same variable, they are the same** on the bench and with `claude -p`, paths aside. `plugin eval` sets `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1`.
- **Without it, a signed-in `claude -p` lacks two paragraphs:** one on pasted text, one on private information. A real cloud session, looked at the same day, had both. To compare the two setups, set the variable for both.
- **A trap of the capture:** with a dummy key and without this variable, other paragraphs change too, such as "When you have enough information to act, act". A signed-in `claude -p` has that paragraph (3 runs of 3), and so did the real session. `capture.sh` sets the variable for this reason.

## What each command is for

| | `claude -p` | `claude plugin eval` |
|---|---|---|
| Purpose, in the documentation | [run Claude Code in scripts and CI](https://code.claude.com/docs/en/headless) | [run a plugin against test cases and score the results](https://code.claude.com/docs/en/plugin-evals) |
| Loads | what an interactive session would: `CLAUDE.md`, hooks, skills, MCP servers | the tested plugin alone: no `CLAUDE.md`, even one that the case writes |
| Repeats, grades, compares with no plugin | no | yes |

`claude -p` will change: `--bare`, which skips the `CLAUDE.md`, the hooks and the skills, ["will become the default for `-p` in a future release"](https://code.claude.com/docs/en/headless). A runner based on `claude -p` must then ask for them.

## Which one to use (proposal)

This supposes that the bench puts the `CLAUDE.md` in the request, which its script does not do yet. Several rows match -> take the lowest one.

| To test | Use | What it cannot show | Evidence |
|---|---|---|---|
| A skill, or a plugin's hook | bench | the effect of the other skills and rules of a real project | the documented purpose of `plugin eval`; not compared here |
| A `CLAUDE.md` rule, whatever the size of the file | bench | rules in subfolders, and probably in subagents | the same text received, this report. Same results: [40 of 40 both ways](../2026-12-31-real-claude-md/README.md), one clear rule, with the hook |
| Project settings and project hooks, `CLAUDE.md` files in subfolders | `claude -p` | a person's answers during the session | the bench [does not load them](https://code.claude.com/docs/en/plugin-evals) |
| A whole session: push, pull request, several turns | real session | a rate: each one is started and read by hand | not tested. On six one-request tasks, [16 sessions](../2026-12-24-eval-vs-sessions/README.md) agreed with the bench |

`claude -p` has no isolation, repeats, grading or price limit for a series: a script must add them.

## Earlier conclusions that rest on `claude -p`

A `CLAUDE.md` in the temporary folder of a cloud session, its scratchpad, [is not loaded](../2026-12-31-real-claude-md/scratchpad-check/README.md). So we looked for where each earlier test ran. An agent made this list from the files, and it was not checked row by row. Bold marks the rows to doubt first.
"Text seen" means that the files say the agent quoted the tested text, or that the two versions gave different results.

| Date | Conclusion | Folder | Text seen |
|---|---|---|---|
| 10-10 to 10-12 | critical-pass rule and its variants, test-axis rewrite, boundary clause | unknown | yes |
| 10-12 | `verify-sources` wordings have no effect | unknown | not concerned: text passed on the command line |
| 10-24 | `write-skill` 2.4.0: the baseline already passes | unknown | yes |
| 10-24, 10-28 | skills installed by a hook reach the agent | unknown | not concerned: hook |
| 10-25 | `search-first` line adopted, 3 of 3 against 0 of 3 | unknown | yes |
| 11-06 | two rules on claims and objections dropped | unknown | yes |
| 11-07, 11-09, 11-15 | `backlog`: loading rates, owner steps | unknown | not concerned: skill |
| 11-08 | scan-skills rule adopted | in a scratchpad, inferred | yes |
| 11-16 | the bench calibrated on the 11-15 rates | unknown | not concerned: skill |
| 11-16 | dated-names rule adopted, 8 of 8 | unknown | not recorded |
| **11-22** | **dated-names rule missed under both wordings** | **unknown** | **not recorded** |
| 11-22 | an owner's opinion flips the recommendation; drift rule at 1 then 2 of 5 | unknown | not recorded |
| 11-23 | no gap between the two runners on one case | unknown | not recorded |
| **11-27** | **`claude -p` fails 0 of 6 where real sessions pass** | **unknown** | **not recorded** |
| 12-18 | delegation rule: 8 of 8, test waived | elsewhere | not recorded |
| 12-22 | `search-first` 1.1.0; rules loaded at the start of a session | unknown | not concerned: skill, hook |
| 12-27 | whole session with the bench's skill | unknown | not concerned: skill |
| 12-31 | clear rule, 40 of 40 | elsewhere | yes |

Two undated tests, of `write-hook` and `write-guide`, gave the skill in the prompt and are not concerned. All dates are in 2026, and most of these tests are in NormandErwan/Claude.

**Why the two rows in bold:** failures with a rule that may never have arrived say nothing about the rule. For the four other rows "not recorded", nothing says whether the text arrived.

## What it does not prove

- **Weakest point: this shows what is sent, not what it changes.** Only paid runs can say whether the place or the sentence makes a rule better followed. On the one rule tested so far, nothing changed.
- One version of Claude Code, one model, one case. The next version may send something else: run `capture.sh` again.

## To run it again

`./capture.sh <new folder outside any scratchpad>` prints, for each way and size, what [`read-requests.py`](read-requests.py) finds in the requests.
