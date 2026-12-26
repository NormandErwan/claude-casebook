# run-eval-bench-evals: Write and pass the eval bench's own evals
- **Status:** blocked: paused by the owner on 2026-12-26 until #108 is merged, so that the cases score the text that will ship
- **Cost:** high
- **Gain:** high
- **Context:** a plugin enters the marketplace only once its evals pass (`CLAUDE.md`). The nine cases are in `plugins/bench-rules/SPEC.md`, "Rule-to-case list". The same section asks for 15 trigger cases, one run each, about $3 (owner, 2026-12-26). Estimate for the nine: $17 to $26 on Opus, from 8 to 13 runs per case at $0.21 (the price of a `backlog` run) and one more arm for case 8; a reader of the judge's FAILs and arms with one rule removed (about $1.30 each) come on top. From the [Opus report](../../docs/evidence/2026-12-25-removed-rule-on-opus/README.md): a run of `backlog` on Opus costs 1.8 to 2 times Sonnet. A request that pushes against the tested rule makes the run without the rule fail more easily: word requests neutrally, or say so with the result. `compare` counts the denials of the runs with the plugin only: before concluding that a case fails without the plugin, read `denials` and `ungranted` in the `without` rows of `<name>.runs.jsonl`, since a run stopped by a refused tool proves nothing about the plugin (owner, 2026-12-26).
  Decisions (owner, 2026-12-26): no Bash grant in the first series, so that the tested agent cannot launch a paid eval itself; a bonus step may then run cases 5, 7 and 9 with Bash, on its own estimate and go-ahead. Case 8 runs first, against a copy without the session-start line: removing the line afterwards would void the other pilots. The owner then decides whether the line stays, and the trigger cases run on the version kept. One copy of the plugin per case, since changing any file of a copy voids its pilots. Weekly gauge at the start: 13 %. The nine cases are approved as written ("les cas sont très bien").
- **Next:** once #108 is merged into `feat/publish-eval-bench`, merge that branch into this one (`test/run-eval-bench-evals`, #107) and set the status back. Then step 2 below, once the owner has agreed to the budget of steps 2 and 3 ($7 at most, asked on 2026-12-26, not answered yet).

  | Step | Work | Estimate |
  |---|---|---|
  | 1, done | 24 cases in `plugins/bench-rules/evals/`; each grader tried on one good and one bad reply, 38 verdicts of 38 as expected (Haiku agent). Two graders were made clearer after that, and not tried again: `credits-neither`, `commit-message-records` | $0 |
  | 2 | `session-start-line`: pilots with and without the line, then 5 to 10 runs of each. The copy without the line passes both its pilots -> stop before the series and tell the owner | $2.5-4.6 |
  | 3 | The eight other cases without the plugin, one run, a second if the first passes. Never fails -> fix the case, or the owner declares it uncovered | $1.2-2.4 |
  | Stop | The owner decides whether the line stays | |
  | 4 | Pilots of the eight cases with the plugin, read in full | $1.7 |
  | Stop | New estimate from the pilots, for the owner | |
  | 5 | Series: 5 runs per case, 5 more at 4 of 5 | $8.4-16.8 |
  | 6 | The 15 trigger cases, one run each, on the version kept | about $3 |
  | 7 | Independent reader for the judge's FAILs, `scan`, then `SPEC.md` (evidence, status), the `casebook/provenance.md` row, `costs.md`, this task | $0 |
  | Bonus | Cases 5, 7 and 9 with Bash | to estimate |

  Basis: $0.21 a run with the plugin, $0.15 without, from `backlog` on Opus. Another skill, so weak until step 4.

  How to run it:
  - Before each paid step, write its estimate in `costs.md` of NormandErwan/claude-traces (`add_repo`, then clone); its clone is also the `--traces` directory. Commit the traces after `scan`.
  - One copy per case: the whole plugin, with only that case in `evals/`, in `arms/<case>/bench-rules`. Without the line: the same as `bench-rules-no-line`, its `SessionStart` entry removed from `hooks/hooks.json`; check with `bench-rules.py diff`.
  - `preflight` never runs a no-plugin arm by itself. Build an empty one: `bench-rules.py build --out arms/<case>/no-plugin --evals <dir with that case>`. Its `fired` grader always fails: a case fails without the plugin only if another grader fails.
  - Flags, the same for every arm: `--scaffold --allow-tools Write Edit`, and `--model` for Opus 5.6 (the cases name no model).
  - The skill does not load in a pilot with the plugin -> the request asks for it by name in that arm only, and the result says so. Not for `session-start-line`.
- **Done when:**
  - [ ] each planned case fails without the plugin, or is declared uncovered with the owner's reason
  - [ ] the cases pass on Opus 5.6 with the number of runs of NormandErwan/Claude `docs/publication-threshold.md`, or the owner has accepted a named limit
  - [ ] result and cost are in the plugin's `casebook/provenance.md` row, and the cost gap in `costs.md` of NormandErwan/claude-traces
