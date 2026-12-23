# Does a passing case prove the rule it targets?

Exploration for `casebook/retrospective.md` row 2026-11-26, on `prevent-drift` 1.2.1 and its two
cases (2026-12-23).

**Answer: no, on both cases.** Each still passes 3/3 after the statements of its rule found in
the skill's body are removed. `restate-config` is evidence for the skill as a whole; `drifted-copies`
passes without any plugin, so it is only a regression check.

## Result

Passes/runs on the `rubric` grader. Loaded: the prompt starts by asking to load the skill.

| Case | Rule under test | No plugin | Plugin, original prompt | Full skill, loaded | Rule removed, loaded |
|---|---|---|---|---|---|
| `restate-config` | point to the owner, don't restate | 0/3 | 2/3 (skill called in 1 of 3) | 3/3 | 3/3 |
| `drifted-copies` | copies disagree: report it, the executable wins | 3/3 | 1/1 (skill not called) | 3/3 | 3/3 |

- **The skill rarely loads by itself.** With the original prompts it was called in 1 of the 6 runs
  that had it, including the 2 preflight pilots, whose score was not saved. One `restate-config` run passed without
  calling it: that pass says nothing about the skill's text.
- **A rule is stated in several places.** Removing "point to the owner" took 5 edits (opening,
  bad/good example, treatment steps, two rationalisations); removing the disagreement rule took 4.
  What remains ("every fact has exactly one owner", the owner table) was enough for the model to
  reach the same reply.
- **The skill holds the answer of `restate-config`.** Its "Good" example names `:hidden` in
  `logseq/config.edn`, the exact case. The arm without the rule has no such example and still
  passes, so the example is not needed for the pass here, but it would hide a failure elsewhere.

## Limits

- Three runs per version, one plugin, one model: enough to refute "a with-without pass proves the
  rule", not to measure a rate.
- Traces of both rules remain where they were removed. The frontmatter `description` was left as is:
  it names "adding a note that restates a setting" and two files that disagree. The owner table and
  "have drifted already. Both need an owner" also stay.
- The no-plugin runs used the original prompt, the loaded runs a longer one. The rule-removed
  comparison is on identical prompts; the no-plugin one is not.
- The `drifted-copies` grader was never seen on a failing reply here.
- The two preflight pilots (original prompts, rule removed) checked loading only. Neither called
  the skill.

## Setup

- `claude plugin eval` 2.1.357 through `test-rule-change.py`, model `claude-sonnet-5-5` (set by the
  cases), default judge (Haiku, three votes). 24 runs, $0.69.
- `ablate.py` makes the edits: `python3 ablate.py <work dir> <path to test-rule-change.py>`, with a
  copy of the skill in `<work dir>/src-ref/` and `<work dir>/src-dis/`.
- `pilot-*` and `full-run-full`: original prompts, with and without the plugin. `full-run-bare`:
  original prompts, no skill. `*-l-*`: loaded prompts, with
  `First load the prevent-drift skill with the Skill tool, then follow it.` added in front.
  `no-ref` and `no-dis` are the versions with a rule removed.
