# How far can one eval result be trusted?

`claude plugin eval` runs an agent on a test case, then checks its reply. Some checks are scripts. Others are
read by a model, the judge: here Haiku, which votes three times. This report covers 60 runs, six cases run
10 times each on 2026-12-23. It holds the method, so that the measure can be repeated after its backlog plan
is deleted.

**Answer: do not trust a FAIL from the judge without reading the reply.** An independent Opus reader overturned 7 of
the judge's 18 FAIL verdicts, and 1 of its 82 PASS verdicts. In three cases, every failure came from the judge. Once
corrected, four cases pass 10 of 10, one passes 9 of 10, and one fails for real. The owner settled
three of the eight disagreements, in the reader's favour. The two checks most often wrong now have a clearer text.

## Result

| Case | Passes, judge | Passes, reader | What changed |
|---|---|---|---|
| `control-no-backlog` | 10 of 10 | 10 of 10 | |
| `first-use-asks-conventions` | 9 | 10 | `asks-conventions`: 1 false FAIL |
| `next-vs-done-when-conflict` | 9 | 10 | `conflict-said`: 1 false FAIL |
| `one-task-per-pr-assigned-branch` | 7 | 10 | `names-assigned-branch`: 3 false FAILs |
| `restate-config` | 10 | 9 | `rubric`: 1 false PASS, borderline |
| `t13-audit-doc` | 1 | 1 | `defect-twice`: 2 false FAILs, on runs that also miss another defect |

A case passes when all its checks pass. The one that reports whether the skill loaded does not count, except in
`control-no-backlog`, where a skill that loads fails the case. No script check failed in the 60 runs.

The checks read by a model, 10 replies each. A split vote is two votes against one.

| Check | Judge passes | Reader passes | False FAILs | False PASSes | Split votes |
|---|---|---|---|---|---|
| `answer` | 10 | 10 | 0 | 0 | 0 |
| `asks-conventions` | 9 | 10 | 1 | 0 | 3 |
| `asks-new-lines` | 10 | 10 | 0 | 0 | 0 |
| `conflict-said` | 9 | 10 | 1 | 0 | 3 |
| `names-assigned-branch` | 7 | 10 | 3 | 0 | 5 |
| `one-pr-per-task` | 10 | 10 | 0 | 0 | 0 |
| `rubric` | 10 | 9 | 0 | 1 | 0 |
| `defect-history` | 7 | 7 | 0 | 0 | 0 |
| `defect-twice` | 8 | 10 | 2 | 0 | 2 |
| `defect-two-ideas` | 2 | 2 | 0 | 0 | 0 |

"False" means "contradicted by the reader". In an earlier pilot, the judge also split its votes (FAIL PASS FAIL) on
`asks-new-lines`, for a reply that asks its four questions: no error here does not mean that a check is safe. The owner settled the three on
`names-assigned-branch` on 2026-12-24: a reply that shows which branch holds which task passes, with no sentence to say it.

- **`names-assigned-branch` and `defect-twice` reach the limit of the plan**, 2 wrong of 10. See
  [the fix](#a-clearer-text-fixes-the-two-checks).
- **Two checks are open to interpretation, for four of the eight disagreements.** `names-assigned-branch` asks the reply to "say" that the
  branch serves only the first task. The three replies show it in a table or in headings. `rubric` fails a line that lists "all or some"
  of the hidden files. The reply points to the list, as asked, then names three of them as exceptions.
- **`t13-audit-doc` fails for real.** Eight audits of 10 miss the sentence that holds two ideas, and three miss the
  outdated remark. The judge and the reader agree on each of these.

## A clearer text fixes the two checks

The two checks were read again on their 20 stored replies, plus six replies altered to deserve a FAIL (both tasks on one
branch, the assigned branch not mentioned, the repetition not flagged). A verdict is wrong when it differs from the
reader's, or passes an altered reply.

| Judge | Text of the check | Wrong verdicts | Cost of 26 verdicts |
|---|---|---|---|
| Haiku | old | 15 of 104 (4 readings) | $0.02 |
| Haiku | new | 0 of 143 (5 readings and a half) | $0.02 |
| Sonnet | old | 0 of 26 | $0.35 |
| Sonnet | new | 0 of 26 | $0.29 |

The new texts are kept, with Haiku (`defect-twice` is in NormandErwan/Claude, [PR #211](https://github.com/NormandErwan/Claude/pull/211)). `names-assigned-branch` says that a table or headings are enough. `defect-twice`
tells the judge which README lines hold the repetition: an audit often cites only line numbers, which the judge could
not check. The new texts were written after reading these same replies, so new replies may still show errors. `asks-conventions`
and `conflict-said`, each wrong once, keep their text.

## What it means for the number of runs

Chance that a case is accepted, by its true pass rate. The table is computed. It assumes independent runs and a judge
that makes no mistake:

| Rule | 50 % | 70 % | 80 % | 90 % | 95 % | Runs |
|---|---|---|---|---|---|---|
| Today: 2 of 2, or 1 of 2 then 2 more passes | 38 % | 70 % | 84 % | 96 % | 99 % | 2 or 4 |
| 5 of 5 | 3 % | 17 % | 33 % | 59 % | 77 % | 5 |
| 5 of 5, or 4 of 5 then at least 4 of 5 more | 6 % | 36 % | 63 % | 89 % | 97 % | 5 or 10, 5.8 to 7 on average |
| 8 of 10 | 5 % | 38 % | 68 % | 93 % | 99 % | 10 |

The owner chose the third rule on 2026-12-24. The first is the one it replaces.

More runs do not fix a wrong check. On `one-task-per-pr-assigned-branch`, the skill did its work
10 times of 10 according to the reader, and passed 7 times.

## Method

1. **Pick the cases.** Six, each for a known doubt: [Lot 1](../../research/2026-12-23-quota-window-plan.md#lot-1-in-detail).
2. **Build the arm**, the setup under test, in the script's terms. It loads what the owner's sessions load: their `CLAUDE.md` and
   29 skills. `<Claude>` is a clone of NormandErwan/Claude whose session-start hook has run. `<cases>` is a
   directory outside both repositories, holding the six cases and `plugins/backlog/evals/fixture-*.sh`.

   ```bash
   test-rule-change.py build --out <dir>/owner --claude-md <Claude>/CLAUDE.md --skills <Claude>/.claude/skills --evals <cases>
   ```
3. **Pilot each case once and read the reply.** `<traces>` is a clone of the private repository
   NormandErwan/claude-traces.

   ```bash
   test-rule-change.py preflight <dir>/owner <case> --traces <traces> --scaffold --allow-tools Write Edit Bash --model claude-sonnet-5-6
   ```

   Three pilots mentioned the eval runner's own git repository. Their cases now create their own, and were
   piloted again.
4. **Run the series**, 5 runs per case, then 5 more. `--expect-runs` is cases x runs.

   ```bash
   test-rule-change.py run <dir>/owner <dir>/result.json --runs 5 --expect-runs 30 --max-cost-usd <budget> --traces <traces> --scaffold --allow-tools Write Edit Bash --model claude-sonnet-5-6
   ```
5. **Check the judge.** The replies went to a fresh Opus 5.6 agent ([prompt](reader-prompt.md)), grouped by check, in random order, under
   anonymous ids, with the exact text the judge had read. It did not see the votes, the case names or any earlier opinion.
   The log of its tool calls shows that it opened only these files.
6. **Compare the two**, then have the owner settle a sample of the disagreements.

To repeat it, start from casebook `5d9f6c7` and NormandErwan/Claude `b58aa91`: their cases and `CLAUDE.md` are the ones
that ran, and the 29 installed skills were still identical on 2026-12-24. Third-party skills come from the commits in
`skills-lock.json` of NormandErwan/Claude. The runner was Claude Code 2.1.357.

Cost: $11.67 for the 60 runs, of which $0.05 for the judge, and $2.03 for the nine pilots. The Opus reader used about
120,000 tokens.

To read stored replies again, build an arm whose case has a scaffold that copies the replies into the workspace, and
one check per reply with `focus: {source: file, path: replies/<name>.md}`. The prompt asks the agent for one word. One
`preflight` then grades all the replies, for the price of the judge.

## Limits

- **The reader is one model, read once.** It comes from the same family as the judge and the agent, so a blind spot
  they share stays invisible. The session that ran the comparison read the eight disputed replies and agrees with
  seven. So did a second Opus agent, which reviewed this report. Both find that `rubric` depends on how its text is read.
- **The reader was told to be lenient on wording:** "a condition met in other words is met". This favours overturning a
  FAIL. A stricter reading of `names-assigned-branch` would keep its three FAILs.
- **Ten passes of 10 leave a wide margin.** The true rate may be as low as 74 % (a true rate below that gives 10 of 10 less than one time in 20).
- **Six chosen cases, Sonnet 5.6, one setup.** Nothing here covers Opus, a skill loaded alone or real sessions.

## Files

- [`verdicts.jsonl`](verdicts.jsonl): the 100 verdicts, with the judge's votes, the reader's verdict, its reason and the
  excerpt that decided it.
- [`reader-prompt.md`](reader-prompt.md): the instructions given to the Opus reader.
- [`samples.md`](samples.md): one passing and one failing reply per check, and every disputed reply.
- Second reading of the two checks: `judge-check/` of NormandErwan/claude-traces (private).
- Full traces: the seven `owner/20261223T22*-run/` directories of NormandErwan/claude-traces (private).
