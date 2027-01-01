# Changelog

What a user of the `ab-test-instructions` plugin needs to know about each version, newest first, in the format
of [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions before 0.14.0 are recorded in
the `test-rule-change` rows of
[`casebook/provenance.md`](https://github.com/NormandErwan/claude-casebook/blob/main/casebook/provenance.md).

A change that a user notices adds a line under `## [Unreleased]` in the same pull request. The pull
request that bumps the version renames that heading to `## [X.Y.Z] - YYYY-MM-DD`; the section becomes
the notes of the GitHub Release once the marketplace lists the plugin.

## [Unreleased]

### Added

- `ab-test-instructions.py grade` has the judge grade stored replies with one check, and lists the verdicts that
  differ from the ones you expect. Use it to try a new text of a check, or another judge, without paying for
  the agent again. The skill asks for it before a full run.
- `ab-test-instructions.py regrade` reads again the verdicts that `run` could not, for example when its budget ran out.
- `--deciding CASE/CHECK`, on `run` and `regrade`: Sonnet reads every verdict of that check again, the PASSes too, since a
  wrong PASS without the rule makes a useful rule look useless. Expect about $0.24 per check for 2 x 15 runs.
  The skill says which checks decide.
- `compare` shows how many FAILs and PASSes were overturned, and warns when a verdict was not read again or when the
  arms had other deciding checks.
- The skill says how many runs a comparison takes and when a gap is real: 5 runs per arm, and stop only if
  p < 0.01; otherwise 10 more, and conclude on the 15 at p < 0.05. A test can take three times as many runs as before.
- `compare --deciding CASE/CHECK` prints the p-value of that check, the chance that luck alone gives such a gap, and
  what to conclude at 5 and 15 runs per arm. It warns when a run has no verdict on that check, when the check was not
  named to `run`, and when one launch holds more than 5 runs.
- `compare` adds up the result files of the same name, one per launch, as one arm.
- The skill asks for a case that passes without the change when the change may make something else worse. If that case
  passes less often with the change, the agent reads the failed replies, then proposes a new series to you.
- The skill asks to run the older cases again when a tested text is reworded, not only the case for the new behaviour. This is a new series,
  with its own go-ahead.
- The skill asks to start both versions side by side in each launch, or less than an hour apart, and to run the old version again
  instead of reusing the results of an earlier series.
- The skill asks to check that the agent could do what a case forbids. Otherwise, an agent that holds back proves nothing.

### Changed

- `ab-test-instructions.py run` has Sonnet read the FAILs of the judge (Haiku) again, and `compare` counts Sonnet's
  verdict, instead of the agent reading each FAIL. Expect about $0.008 more per FAIL, taken from what the runs
  left of `--max-cost-usd`. `--second-judge` names another model, or `none`. After another judge than Haiku, nothing is read
  again unless you name the second one.
- `compare` refuses arms with different numbers of runs.
- The agent now receives the tested `CLAUDE.md` like a real one: before the request, with the sentence that Claude Code adds, and whole.
  Until now, a text above 10,000 characters was cut, without a message. `preflight` and `run` check what the agent would receive
  before they pay. Your own `~/.claude/CLAUDE.md` is left out of the test. Build your arms again: older ones are refused, and a result obtained before this version is not
  comparable. In `diff`, the text is now `claude-md.txt`, not `hooks/claude-md.txt`.
- The agent also receives the git status after the tested `CLAUDE.md`, as with a real one. Placed before the text, it lowered how often
  a vague rule was followed in our tests: 48 runs of 100, against 84 once moved. With `Bash` granted, the order cannot be changed without losing Claude Code's own rules on
  commits, so `preflight` and `run` print a warning.
- `run --ablation with-without` refuses an arm with a `CLAUDE.md`, because both sides would receive it. Build a second arm without
  `--claude-md` instead.
- `preflight` and `run` warn when the `CLAUDE.md` seems to import a file (`@README.md`): the agent does not receive its content.
- A case tested with a `CLAUDE.md` needs its request in `prompt.md`, not starting with `/`.
- The skill no longer sends you to `claude -p` to test a real `CLAUDE.md`. It keeps it for project settings, project hooks and a `CLAUDE.md` in
  a subfolder, and warns that a `CLAUDE.md` in a session's scratchpad is not loaded.
- The skill is shorter: advice on `claude -p` and on keeping traces is in two files, read only when needed.
- The skill explains what a case is and why each rule needs one, and what to write for a rule that needs no A/B test.
- One or two runs without the change no longer count as a measured gap: they only show that the case can fail.

## [0.15.0] - 2026-12-27

First version listed in the marketplace.

### Added

- A README for the plugin: what to install first, a first test, and the script run by hand.

- `ab-test-instructions.py compare` shows the model and the Claude Code version of each arm, and warns when the
  arms ran on different models, or when it cannot tell. It still writes the table. The model is read
  in the traces by `run`; for a result of an earlier version, the table shows the model asked for,
  marked `(requested)`.
- `ab-test-instructions.py scan DIR` looks for secrets in kept traces, results and files, and prints where
  without showing the value. `preflight` and `run` do the same on what they keep, and warn. It needs
  Betterleaks (`pip install betterleaks-cli`); without it, both say that nothing was checked.
- The skill asks for each case to be described before its first run in a test: objective,
  preconditions, inputs and expected result, four fields of a test case in ISO/IEC/IEEE 29119-3:2021.
- The skill orders the runs: first a test whose result may change the tested text, then every case
  without the change.
- The skill shows its test plan and waits for your go-ahead before the first paid run, pilots included.
  Giving a model or a number of runs in the request no longer counts as that go-ahead.

### Changed

- The plugin, its skill and its script are named `ab-test-instructions`; they were `bench-rules`. The
  subcommands and their flags are the same.
- The environment variables follow: `BENCH_RULES_TMPDIR` is `AB_TEST_INSTRUCTIONS_TMPDIR`, and
  `BENCH_RULES_TRACES` is `AB_TEST_INSTRUCTIONS_TRACES`. The old names are ignored without a warning.
- The skill is about a sixth shorter, with the same rules: what the script says when it refuses is no
  longer repeated in the skill, and each step is a list.

### Removed

- The reminder printed at each session start. In two trial runs without it, Claude still loaded the skill
  by itself.

### Fixed

- `ab-test-instructions.py compare` counted the runs with a denial or an ungranted tool over both arms of a
  `--ablation with-without` result, while its `Runs` column counts the runs with the plugin only. Both
  now cover the same runs; the denials of the others are in `<name>.runs.jsonl`.

## [0.14.0] - 2026-12-25

First version as its own plugin. It was the `test-rule-change` skill of `casebook` up to 0.13.0, and
now works with no other plugin installed.

### Changed

- The skill is named `bench-rules`, and its script `bench-rules.py`. The subcommands and their flags
  are the same.
- The environment variables are renamed: `CASEBOOK_EVAL_TMPDIR` is `BENCH_RULES_TMPDIR`, and
  `CASEBOOK_EVAL_TRACES` is `BENCH_RULES_TRACES`. The old names are ignored without a warning.
- The hook that blocks a paid `claude plugin eval` typed by hand, and the session-start reminder to
  test a rule change, now come with this plugin.
- A waived test is written in the commit message as `Test waived: <reason>`, and in the repository's
  rule ledger only if it has one.
