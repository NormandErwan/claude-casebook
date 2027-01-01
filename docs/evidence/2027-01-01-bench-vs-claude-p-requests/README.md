# What differs between the bench and `claude -p`?

**Status: done on 2027-01-01. The bench was then changed: it puts the text in the request (#139).**

**Answer: the engine is the same. The bench delivered the `CLAUDE.md` differently, and this could be corrected without leaving it.** The bench is `ab-test-instructions`, which runs an agent on test cases with `claude plugin eval`. That command itself [runs each case as a `claude -p` child process](https://code.claude.com/docs/en/plugin-evals), in an isolated folder.
Three differences could change how a rule is followed: the place of the text, the sentence around it, and its maximum length. All three came from the hook that showed the `CLAUDE.md`. They disappear when the text is put in the request of the case.

**Corrected the same day: putting the text in the request brought a bias.** On one vague rule, the agent followed it less often than the real file. The bench now also moves the git status after the rules, and no large gap shows any more. See [every setup, and what it gives](#every-setup-and-what-it-gives).

## What the model receives

[`capture.sh`](capture.sh) saved the first request of each run, on Claude Code 2.1.358 and Haiku 5.5, with the same rules, case and tools. A stand-in server replaced the API: no model answered, and it cost nothing.

| | Bench before the change (hook) | Bench, text in the request | `claude -p`, real `CLAUDE.md` |
|---|---|---|---|
| Rules received, file of 8,969 characters | 154 of 154 | 154 of 154 | 154 of 154 |
| Rules received, file of 19,989 characters | **33 of 344** | 344 of 344 | 344 of 344 |
| Rules received, file of 59,951 characters | **33 of 1,033** | 1,033 of 1,033 | 1,033 of 1,033 |
| Place of the rules | after the request | before the request | before the request |
| Role of the message that holds them | system | user | user |
| "These instructions OVERRIDE any default behavior" | no | yes | yes |
| The 9 tools | the same | the same | the same |

- **The size limit belongs to hooks, not to a command.** Above [10,000 characters](https://code.claude.com/docs/en/hooks), Claude Code saves a hook's text to a file, and sends only the start and the path. The agent may open the file, but nothing asks it to. `claude -p` with the same hook cuts it too. The bench's hook added about 75 characters of its own.
- **A real `CLAUDE.md` has no such limit.** Claude Code [warns from 40,000 characters](https://code.claude.com/docs/en/memory), with a context of 200,000 tokens, and skips a file over 4 MiB.
- **The text in the request** sits between `<system-reminder>` tags, after the sentence that Claude Code writes itself. Claude Code then sends it as a separate block, as it does for the real file. This is observed, not documented: a later version may stop doing it.
- **A real file cannot be passed to `plugin eval`.** It starts its child with `CLAUDE_CODE_DISABLE_CLAUDE_MDS=1`, and with the user's settings only.
- **What still differs with the text in the request:** the git status comes before the rules instead of after (since corrected, except with Bash), no `CLAUDE.md` exists in the folder, and subagents probably do not receive the rules (not checked). The paths and the list of built-in skills differ too.

### Claude Code's own instructions

- **With the same variable, they are the same** on the bench and with `claude -p`, paths aside. `plugin eval` sets `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1`.
- **Without it, a signed-in `claude -p` lacks two paragraphs:** one on pasted text, one on private information. A real cloud session, looked at the same day, had both. To compare the two setups, set the variable for both.
- **A trap of the capture:** with a dummy key and without this variable, other paragraphs change too, such as "When you have enough information to act, act". A signed-in `claude -p` has that paragraph (3 runs of 3), and so did the real session. `capture.sh` sets the variable for this reason.

## Every setup, and what it gives

Seven ways to give the rules to the agent were run on Haiku 5.5 and Claude Code 2.1.358, with the same tools, and the same case and script check for each rule. Each column of scores is a test of its own. The corrected bench has its own table, below.

| Setup | How the agent receives the rules | Order in the first request | A2, 40 runs side by side | A2, 40 runs, last test | A2, series of 100 | B1, 40 runs, last test | B1, series of 100 |
|---|---|---|---|---|---|---|---|
| **Real file, `claude -p`** | Claude Code loads `CLAUDE.md` | rules, git status, request | 33 | not run | not run | 23 | not run |
| Real file, `claude -p --max-budget-usd` | the same, plus a line "USD budget: ... remaining" | rules, git status, request | 34 | not run | 87 | not run | 35 |
| Text in the request, `claude -p` | the block that Claude Code writes for a real file, put before the request | git status, rules, request | 22 | 22 | not run | not run | not run |
| **Text in the request, git status moved, `claude -p`** | the same block, then a copy of the git status written by hand | rules, git status, request | not run | 34 | not run | not run | not run |
| Text in the request, bench of #139 | the same block, put in front of each case | git status, rules, request | 22 | not run | 48 | 18 | 48 |
| Hook, old bench (before #139) | a `SessionStart` hook of the tested plugin prints the text | git status, request, then the rules, in a system message | 35 | not run | not run | 33 | not run; 9 of 10 on 2026-12-31 |

A2 is "check the main conventions with the user", B1 is "prefer `Done when` if it makes sense" ([report](../2026-12-31-vague-rule-claude-md/README.md)).

- **The way of giving the text changes the score, not the command.** With the text in the request, `claude -p` and the bench score the same.
- **On A2, the place of the git status is at least part of the cause:** moved after the rules, 34 of 40 instead of 22 (p = 0.007).
- **The two earlier setups of the bench do not match the real file on both rules.** The text in the request is too low on A2. The hook is close on A2, and looks too high on B1 (33 of 40 against 23, p = 0.027).
- **The corrected bench shows no large gap on either rule** (since #137). `CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS=1` passes through `plugin eval` and removes its git status, and the bench writes a copy after the rules. 100 runs each, side by side:

| Rule | Corrected bench | Real file, `claude -p` | Gap, 95 % interval |
|---|---|---|---|
| A2 | 84 | 80 | +4 (-7 to +15) |
| B1 | 50 | 46 | +4 (-10 to +17) |

- **With Bash, the bench is not corrected:** this variable would also remove Claude Code's own rules on commits. The git status stays before the rules, and a warning says so.
- **A rule that is always or never followed shows no gap,** except a possible one on one clear rule: 18 of 20 on the bench, 13 of 20 with `claude -p`.

### How to set up each one

- **Real file:** [`run-claude-p.sh`](../2026-12-31-real-claude-md/run-claude-p.sh), outside a scratchpad, where the file is not loaded. The file is committed in the test project, so that the git status stays clean.
- **No `--max-budget-usd` on `claude -p`:** the agent reads its budget. No effect was seen on A2, but it is one more difference.
- **Corrected bench:** the present script.
- **Text in the request:** the script of the bench at commit `8860cc6`, or `text` in [`search-cause.py`](../2026-12-31-vague-rule-claude-md/search-cause.py).
- **Git status moved:** `status` in [`last-test.py`](../2026-12-31-vague-rule-claude-md/last-test.py).
- **Hook:** the script of commit `a1df11a`, `git show a1df11a:plugins/ab-test-instructions/skills/ab-test-instructions/scripts/ab-test-instructions.py`. Texts above 10,000 characters are cut. Its scan for secrets fails unless `betterleaks.toml` sits next to it: run the present `scan` instead.
- **On every side:** `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1`, a clean environment, the same tools, and runs started side by side.
- **Before a series, capture the first request of each side with the exact commands of the series.** The budget line was missed because a simpler command had been captured.
- **An exit code of 1 from the bench can mean only that a run did not follow the rule.** Count the valid runs from the traces.

## What each command is for

| | `claude -p` | `claude plugin eval` |
|---|---|---|
| Purpose, in the documentation | [run Claude Code in scripts and CI](https://code.claude.com/docs/en/headless) | [run a plugin against test cases and score the results](https://code.claude.com/docs/en/plugin-evals) |
| Loads | what an interactive session would: `CLAUDE.md`, hooks, skills, MCP servers | the tested plugin alone: no `CLAUDE.md`, even one that the case writes |
| Repeats, grades, compares with no plugin | no | yes |

`claude -p` will change: `--bare`, which skips the `CLAUDE.md`, the hooks and the skills, ["will become the default for `-p` in a future release"](https://code.claude.com/docs/en/headless). A runner based on `claude -p` must then ask for them.

## Which one to use

The current table is in the skill, ["Which setup"](../../../plugins/ab-test-instructions/skills/ab-test-instructions/SKILL.md#which-setup).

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

- **Weakest point: this shows what is sent, not what it changes.** Only paid runs can say whether the place or the sentence makes a rule better followed. On the clear rules tested, no gap is proven. On A2, a vague one, the place matters ([setups](#every-setup-and-what-it-gives)).
- One version of Claude Code, one model, one case. The next version may send something else, so `preflight` and `run` check it at each launch.

## To run it again

`./capture.sh <new folder outside any scratchpad>` prints, for each way and size, what [`read-requests.py`](read-requests.py) finds in the requests. It needs the script of the bench as it was before the change: `BENCH=<ab-test-instructions.py of commit a1df11a>`. The current script does the check itself, in `preflight` and `run`.
