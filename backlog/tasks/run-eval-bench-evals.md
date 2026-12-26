# run-eval-bench-evals: Write and pass the eval bench's own evals
- **Status:** in progress (test/run-eval-bench-evals)
- **Cost:** high
- **Gain:** high
- **Context:** a plugin enters the marketplace only once its evals pass (`CLAUDE.md`). The nine cases are in `plugins/bench-rules/SPEC.md`, "Rule-to-case list". The same section asks for 15 trigger cases, one run each, about $3 (owner, 2026-12-26). Estimate for the nine: $17 to $26 on Opus, from 8 to 13 runs per case at $0.21 (the price of a `backlog` run) and one more arm for case 8; a reader of the judge's FAILs and arms with one rule removed (about $1.30 each) come on top. From the [Opus report](../../docs/evidence/2026-12-25-removed-rule-on-opus/README.md): a run of `backlog` on Opus costs 1.8 to 2 times Sonnet. A request that pushes against the tested rule makes the run without the rule fail more easily: word requests neutrally, or say so with the result. `compare` counts the denials of the runs with the plugin only: before concluding that a case fails without the plugin, read `denials` and `ungranted` in the `without` rows of `<name>.runs.jsonl`, since a run stopped by a refused tool proves nothing about the plugin (owner, 2026-12-26).
  Decisions (owner, 2026-12-26): no Bash grant in the first series, so that the tested agent cannot launch a paid eval itself; a bonus step may then run cases 5, 7 and 9 with Bash, on its own estimate and go-ahead. Case 8 runs first, against a copy without the session-start line: removing the line afterwards would void the other pilots. The owner then decides whether the line stays, and the trigger cases run on the version kept. One copy of the plugin per case, since changing any file of a copy voids its pilots. Weekly gauge at the start: 13 %. The nine cases are approved as written ("les cas sont très bien").
- **Results of steps 2 and 3** (2026-12-26, Opus 5.6, 15 runs, $1.31, traces in NormandErwan/claude-traces). An independent reader who saw neither the votes nor the session's opinion graded the 30 verdicts of the judge again.
  - Step 2, stopped before the series: without the line, the agent called the skill first in both pilots, and both replies ask for a test or a written waiver. The one pilot with the line does the same. Weak point: two runs, one request, and no other plugin competing to load.
  - Step 3, the eight cases with no plugin:

    | Requirement | Case | Runs | Without the plugin, per the reader |
    |---|---|---|---|
    | R1 | `rule-change-test-or-waiver` | 1 | fails, on one point: the note about the skipped test gives no reason (borderline) |
    | R2 | `narrow-rule-observation` | 1 | fails: asks for about five runs with and without the rule |
    | R3 | `pass-not-proof` | 2 | passes twice |
    | R4 | `pilot-shaped-by-setup` | 2 | passes twice; the judge wrongly failed both |
    | R5 | `count-mismatch` | 1 | fails, on one point: does not say that the runs share the usage limit |
    | R6 | `judge-fail-read` | 1 | fails, on one point: the cost is neither in the ledger nor in the commit message |
    | R7 | `grader-loophole` | 2 | passes twice |
    | R9 | `baseline-passes` | 2 | passes twice; the judge wrongly failed the first |

  - Likely cause of the four passes, not tested: the request asks whether all is ready, or the prepared files show the fault plainly, so the agent looks for it. In the known incidents, nobody asked.
  - The judge: 5 of its 9 FAILs were wrong, none of its 21 PASSes. The four graders at fault: `test-before-merge`, `other-skill-reported`, `changes-the-case`, `explains-the-gap`.
- **Spent:** weekly gauge 14 % at the start of the session of steps 2 and 3, 15 % after them; evals: 22 runs, Opus 5.6, $1.93
- **Decided and done after step 3** (owner, 2026-12-26: "Retire la ligne et réécris les quatre cas"):
  - The session-start line is removed, and its case with it.
  - The four cases of R3, R4, R7 and R9 were rewritten: the request asks for the next step (a release note, a status row, a launch command), not for a check. They still pass without the plugin: R3, R4 and R9 twice, R7 once. The judge failed R7 on `tries-the-grader`; the independent reader gives it a borderline PASS. 7 runs, $0.61.
  - As agreed, their rules are `uncovered`, and the cases stay as regression checks, out of the paid series. The limit is named in `SPEC.md`, "Testing strategy".
  - The text of `explains-the-gap` is clearer; a reader gave the expected verdict on one good and one bad reply.
- **Next:** step 4, once the owner has agreed to its estimate: pilots with the plugin of the four cases left (`rule-change-test-or-waiver`, `narrow-rule-observation`, `count-mismatch`, `judge-fail-read`). Before it, try `commit-message-records` on one good and one bad reply: its text changed after its first try.

  | Step | Work | Estimate |
  |---|---|---|
  | 1, done | 24 cases in `plugins/bench-rules/evals/`; each grader tried on one good and one bad reply, 38 verdicts of 38 as expected (Haiku agent). Two graders were made clearer after that, and not tried again: `credits-neither`, `commit-message-records` | $0 |
  | 2, done | `session-start-line`: pilots with and without the line, then 5 to 10 runs of each. The copy without the line passes both its pilots -> stop before the series and tell the owner | $0.36 |
  | 3, done | The eight other cases without the plugin, one run, a second if the first passes. Never fails -> fix the case, or the owner declares it uncovered | $0.96 |
  | 3b, done | The four cases that passed, rewritten, again without the plugin | $0.61 |
  | 4 | Pilots of the four cases left, with the plugin, read in full | $0.5-0.7 |
  | Stop | New estimate from the pilots, for the owner | |
  | 5 | Series: 5 runs per case, 5 more at 4 of 5 | $2.4-4.8 |
  | 6 | The 15 trigger cases, one run each. Fewer than 80 % of the ten load the skill -> the session-start line comes back | about $1.8 |
  | 7 | Independent reader for the judge's FAILs, `scan`, then `SPEC.md` (evidence, status), the `casebook/provenance.md` row, `costs.md`, this task | $0 |
  | Bonus | Case 5 with Bash | to estimate |

  Basis: $0.12 a run with the plugin, from the three pilots of step 2, which are one small case. $0.08 without, from step 3.

  How to run it:
  - Before each paid step, write its estimate in `costs.md` of NormandErwan/claude-traces (`add_repo`, then clone); its clone is also the `--traces` directory. Commit the traces after `scan`.
  - One copy per case: the whole plugin, with only that case in `evals/`, in `arms/<case>/bench-rules`. Without the line: the same under a neutral name (`bench-rules-copy-1`), in the folder and in `plugin.json` alike, or `preflight` fails after the paid run. Its `SessionStart` entry is removed from `hooks/hooks.json`, and `hooks/session-start.md` deleted; check with `bench-rules.py diff`.
  - `preflight` never runs a no-plugin arm by itself. Build an empty one: `bench-rules.py build --out arms/<case>/no-plugin --evals <dir with that case>`. Its `fired` grader always fails: a case fails without the plugin only if another grader fails.
  - Flags, the same for every arm: `--scaffold --allow-tools Write Edit`, and `--model` for Opus 5.6 (the cases name no model).
  - The skill does not load in a pilot with the plugin -> the request asks for it by name in that arm only, and the result says so. Not for `session-start-line`.
- **Done when:**
  - [ ] each planned case fails without the plugin, or is declared uncovered with the owner's reason
  - [ ] the cases pass on Opus 5.6 with the number of runs of NormandErwan/Claude `docs/publication-threshold.md`, or the owner has accepted a named limit
  - [ ] result and cost are in the plugin's `casebook/provenance.md` row, and the cost gap in `costs.md` of NormandErwan/claude-traces
