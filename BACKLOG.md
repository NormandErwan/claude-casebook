# Backlog

Work not done yet, one `###` section per plan or task. Format and rules: the `backlog` skill.

## Conventions

- Tracker: BACKLOG.md
- New tasks: add without asking
- Finished task: delete its section
- Finished plan: delete its section
- Owner steps: on
- Extra fields: Cost: low|medium|high (low: no eval run; medium: eval runs of about $3 or less; high: an A/B test, eval runs over $3 or an open-ended investigation), Gain: low|medium|high (high: a situation met often, or a rule or skill that acts in every session; medium: an occasional situation, one repository or one skill; low: a narrow case)
- Ids: slug
- Plan fields: none
- Order: plans, their task lists and the task sections are sorted by Gain/Cost (low 1, medium 2, high 3), highest first; ties by higher Gain, then `ready` before other statuses, then the previous file order. In a plan's task list, a task comes after the tasks it is blocked by; Gain/Cost orders the rest. A plan ranks by its best-ranked `ready` task.

## Plans

### backlog-meets-spec: Make the backlog skill meet its spec
- **Source:** `plugins/backlog/SPEC.md`
- **Goal:** the owner's daily sessions on Opus and Sonnet never repeat a known `backlog` incident, so no task is lost or explained twice.
- **Done when:**
  - [ ] every success criterion of the `Source` spec is ticked
- **Tasks:**
  - [x] collect-backlog-incidents
  - [ ] backlog-task-critical-review
  - [ ] backlog-one-task-per-pr
  - [ ] compare-planning-vs-backlog
  - [ ] compare-incremental-vs-backlog-slicing
  - [ ] compare-spec-skill-vs-plugin-specs
  - [ ] check-backlog-ruled-out
  - [ ] backlog-next-vs-done-when
  - [ ] backlog-tracker-plan-question
  - [ ] test-backlog-plugin
  - [ ] roll-out-backlog-release
  - [ ] observe-backlog-30-days

### compare-agent-skills: Know where the installed agent-skills overlap this repository's rules
- **Goal:** for each skill installed from addyosmani/agent-skills that overlaps a rule, skill or plugin of this repository, the owner knows what they share and where they differ, and the repository keeps one rule per case.
- **Done when:**
  - [ ] each overlap below is decided: keep both, drop the repository's rule, or drop the skill from `skills.txt`
- **Tasks:**
  - [ ] compare-planning-vs-backlog
  - [ ] compare-incremental-vs-backlog-slicing
  - [ ] compare-git-skill-vs-claude-md
  - [ ] compare-spec-skill-vs-plugin-specs
  - [ ] calibrate-claude-md-with-context-engineering

### reliable-eval-evidence: Make an eval pass prove what the tested rule adds
- **Goal:** a passing eval case is evidence for the rule it targets, not for the whole plugin or the model's own reading.
- **Done when:**
  - [ ] `test-rule-change` ties each changed rule to a case, or marks it uncovered with its reason
  - [x] where research and eval results live is written in `CLAUDE.md` "Layout"
- **Tasks:**
  - [ ] map-rules-to-cases
  - [ ] move-write-skill-evals
  - [ ] outcome-labelled-cases
  - [x] decide-results-location

### list-evaluated-plugins: List every evaluated plugin in the marketplace
- **Goal:** each plugin under `plugins/` is in `.claude-plugin/marketplace.json`, or the reason it is not is in its `casebook/provenance.md` row.
- **Done when:**
  - [ ] every plugin under `plugins/` listed, or its reason recorded in `casebook/provenance.md`
- **Tasks:**
  - [ ] recheck-write-hook-behaviours
  - [ ] run-casebook-evals
  - [ ] compare-casebook-hook
  - [ ] run-prevent-drift-evals
  - [ ] strengthen-prevent-drift-trigger
  - [ ] run-find-cause-evals
  - [ ] run-write-hook-evals
  - [ ] run-write-skill-evals

### write-skill-current-models: Fit write-skill and write-prompt to current models
- **Goal:** `write-skill`'s and `write-prompt`'s wording, test and benchmark rules are measured on current models and agree with `test-rule-change`.
- **Done when:**
  - [ ] `pressure-a1`..`a3` re-run against the baseline, results in the `write-skill` provenance row
  - [ ] `write-skill` carries the benchmark rules and documents the `background` key
  - [ ] `write-prompt`'s persuasion advice agrees with harness unhobbling, or states why it differs
- **Tasks:**
  - [ ] reconcile-persuasion-unhobbling
  - [ ] skill-background-false
  - [ ] write-skill-benchmark-rules
  - [ ] run-write-skill-evals
  - [ ] reword-write-skill-musts

### repo-upkeep: Keep the casebook's method and tooling current
- **Goal:** the rules and tools of this repository stay right for current models, and an eval run's cost reads in the owner's own terms.
- **Done when:**
  - [ ] every task below is done or dropped with the owner's reason
- **Tasks:**
  - [ ] first-maintenance-pass
  - [ ] pilot-trace-no-cost-cap
  - [ ] cost-as-limit-share

## Tasks

### backlog-task-critical-review: Restate and challenge a task before working it
- **Status:** ready
- **Cost:** low
- **Gain:** high
- **Context:** spec `plugins/backlog/SPEC.md` R7, incident I3. NormandErwan/Claude `RETROSPECTIVE.md` row 2026-11-27 (new-preference, skill-gap): a task was worked to the letter of its `Done when` (match a past 8/8 on an old `CLAUDE.md`) without restating its goal, stakes and history, nor asking whether its premise still held; the owner had to ask twice why the task exists. user: "Une tâche n'est jamais à prendre telle quelle, il faut une prise de recul et un regard critique". Owner accepted, 2026-12-01. Extended 2026-12-18 (owner): NormandErwan/Claude `RETROSPECTIVE.md` row 2026-12-14 (quality effort not sized to a small CLI's audience: docs restating the code, analyzer rules, defensive code); owner's diagnosis: no plan or spec of the goal framed the tasks, so the work drifted; same drift in that repository's recent `write-documents` sessions.
- **Next:** in `backlog` "Work a task": task named -> before acting, check its goal, premise and criteria against current evidence, and check that it serves its plan's `Goal`; a task in no plan, or a plan whose `Goal` does not say for whom and for what use -> write that framing first (`spec-driven-development`) and have the owner confirm it. Then state its goal, the goal it serves, the stakes, its history, and any criterion that no longer holds, with the decision pending. Bump the version; write the case, run it only in `test-backlog-plugin` (spec `Testing strategy`); update R7 in the spec in the same PR.
- **Done when:**
  - [ ] the rule is in `backlog`, with a case for I3 under `plugins/backlog/evals/` (scored in `test-backlog-plugin`)
  - [ ] a case where a task with no framed goal gets its framing written before any work
  - [ ] the spec's R7 row names the new rule and cases, status `unverified` until `test-backlog-plugin`
  - [ ] the 2026-11-27 and 2026-12-14 (quality effort) rows in NormandErwan/Claude read `applied - PR#<n>`

### roll-out-backlog-release: Roll out the scored backlog release to the repositories using it
- **Status:** ready
- **Blocked by:** test-backlog-plugin
- **Cost:** low
- **Gain:** high
- **Context:** owner, 2026-12-19: once the plan's rule tasks are merged and scored in one run, the new version is tried in real use in the other repositories using `backlog`; `observe-backlog-30-days` and `check-backlog-ruled-out` rely on it. Updating the plugin in those repositories is the owner's to do. Requirements: all.
- **Next:** take the version tagged after `test-backlog-plugin` (`git ls-remote --tags origin 'backlog--v*'`); list the repositories using `backlog` (the spec's `Ledgers checked` line, completed by `collect-backlog-incidents`) and how each installs it; check the exact update command in the Claude Code docs, then write the `Owner steps` here, one per repository.
- **Done when:**
  - [ ] `Owner steps` written, one per repository, each with its exact command, `Check` and `Undo`; status `owner steps pending`
  - [ ] the owner confirms each repository runs the release; the roll-out date is written in `observe-backlog-30-days`
- **Out of scope:** fixing an incident met in use (a new task in this plan).

### observe-backlog-30-days: Check 30 days of use after the release that closes the last open incident
- **Status:** blocked: starts when the release that closes the last open incident of `plugins/backlog/SPEC.md` is rolled out
- **Blocked by:** roll-out-backlog-release
- **Cost:** low
- **Gain:** high
- **Context:** spec `plugins/backlog/SPEC.md` success criterion (owner, 2026-12-19): 30 days of daily use with no known incident filed again; a requirement with no incident is `met` at the end of it, with the stated limit (a situation that never arose is untested). Requirements: all.
- **Next:** on the roll-out date, write the day-30 date here; on that date, grep the ledgers on the spec's `Ledgers checked` line for `backlog` rows dated after the release.
- **Done when:**
  - [ ] each row found is mapped to a requirement in the spec, or none found
  - [ ] the spec's statuses updated: `met` where no incident recurred, a new task where one did
- **Out of scope:** Haiku (out of scope for V1).

### backlog-one-task-per-pr: Keep one branch and one PR per task when the session has one assigned branch
- **Status:** ready
- **Cost:** low
- **Gain:** medium
- **Context:** spec `plugins/backlog/SPEC.md` R18 (owner agreed, 2026-12-19), incident I6. NormandErwan/Blogpaper `RETROSPECTIVE.md` row 2026-12-12: an agent bundled several backlog tasks into one PR because the session had one assigned branch, despite `backlog` "Work a task" ("One task fits one PR"). The rule exists; the session's branch assignment won over it. `CLAUDE.md` already asks to rename an assigned branch before the first push.
- **Next:** in `backlog` "Work a task": several tasks worked in one session -> one branch and one PR per task, whatever branch the session was given, without asking; the reply says so when the session's branch served the first task only. Bump the version; write a case for I6 (a fixture with two ready tasks, a prompt asking for both, a branch already assigned) that fails without the rule; run it only in `test-backlog-plugin` (spec `Testing strategy`); update R18 in the spec in the same PR.
- **Done when:**
  - [ ] the rule is in `backlog` "Work a task" and its `Red flags`, naming R18
  - [ ] a case for I6 exists under `plugins/backlog/evals/` (scored in `test-backlog-plugin`, with the skill and without it)
  - [ ] the spec's R18 row names the rule and the case, status `unverified` until `test-backlog-plugin`
  - [ ] the NormandErwan/Blogpaper 2026-12-12 row reads `applied - PR#<n>` (an owner step if the session cannot edit that repository)
- **Out of scope:** how the harness assigns branches; opening the PRs for the owner; other repositories' rule files.

### compare-planning-vs-backlog: Compare planning-and-task-breakdown with the backlog skill
- **Status:** ready
- **Cost:** low
- **Gain:** medium
- **Context:** Origin: session_01RGXu8aDaQ2B2iSwPPByzmL; owner, 2026-12-19: where an installed skill of addyosmani/agent-skills overlaps an element of this repository, study the likenesses and differences in depth, here, before choosing. `planning-and-task-breakdown` writes `tasks/plan.md` and `tasks/todo.md`; `backlog` already says its planning tool writes its tasks in `BACKLOG.md` ("Plan a goal"). Both slice vertically, order by dependency and give each task criteria.
- **Next:** read both skills side by side; list rules in one and not the other (checkpoints between phases, task size, parallelisation, dependency graph, "Definition of Done" reference), and check each against `plugins/backlog/SPEC.md`.
- **Done when:**
  - [ ] a table of likenesses and differences is in the PR body, each row with the deciding evidence
  - [ ] each difference is either a task here, a line in `backlog` (with its spec row), or "keep as is" with the reason
- **Out of scope:** changing the upstream skill.

### compare-incremental-vs-backlog-slicing: Compare incremental-implementation with backlog's task slicing
- **Status:** ready
- **Cost:** low
- **Gain:** medium
- **Context:** Origin: session_01RGXu8aDaQ2B2iSwPPByzmL; owner, 2026-12-19: where an installed skill of addyosmani/agent-skills overlaps an element of this repository, study the likenesses and differences in depth, here, before choosing. Owner idea: use `incremental-implementation` to cut an oversized task taken from the backlog. `backlog` "Add a task" already splits on "and" in the title, more than one session or more than three criteria; the skill adds slicing strategies (vertical, contract-first, risk-first) and scope rules.
- **Next:** compare the two sets of rules; try the skill on one real oversized task of this file and record whether it splits better than the `backlog` rule alone.
- **Done when:**
  - [ ] the try's task and result are in the PR body
  - [ ] decision recorded: `backlog` points to the skill when a task is too big, copies a rule from it, or neither
- **Out of scope:** the skill's implementation rules (simplicity, feature flags) beyond slicing.

### compare-git-skill-vs-claude-md: Move duplicated git rules from CLAUDE.md to git-workflow-and-versioning
- **Status:** ready
- **Cost:** low
- **Gain:** medium
- **Context:** Origin: session_01RGXu8aDaQ2B2iSwPPByzmL; owner, 2026-12-19: where an installed skill of addyosmani/agent-skills overlaps an element of this repository, study the likenesses and differences in depth, here, before choosing. Owner rule, 2026-12-19: on git, the skill wins over `CLAUDE.md` where they duplicate. `CLAUDE.md` holds "Before pushing", "Releasing" and "Code, docs, commits and PRs -> English"; the skill holds atomic commits, commit types, branch naming, sizes and tagging in general. Only repository-specific rules (CI tag job, English) must stay in `CLAUDE.md`.
- **Next:** list each git line of `CLAUDE.md` against the skill; a line the skill covers is removed, a line that adds a repository fact stays.
- **Done when:**
  - [ ] every git line of `CLAUDE.md` is kept (with what it adds) or removed (with the skill section that covers it), in the PR body
  - [ ] if `CLAUDE.md` changes: `test-rule-change` evidence per its rule
- **Out of scope:** the harness's own branch and PR rules, which the skill does not override.

### compare-spec-skill-vs-plugin-specs: Compare spec-driven-development with the SPEC.md of the plugins
- **Status:** ready
- **Cost:** low
- **Gain:** medium
- **Context:** Origin: session_01RGXu8aDaQ2B2iSwPPByzmL; owner, 2026-12-19: where an installed skill of addyosmani/agent-skills overlaps an element of this repository, study the likenesses and differences in depth, here, before choosing. `plugins/backlog/SPEC.md` (and `CLAUDE.md` "Plugin with a SPEC.md -> read it") already hold a spec format with requirements, `Boundaries`, `Testing strategy`, `Evidence` and statuses; the skill asks for six areas (objective, commands, structure, style, testing, boundaries) and delta specs. `backlog-task-critical-review` already cites the skill for framing a goal.
- **Next:** read the skill and `plugins/backlog/SPEC.md`; map each section of one onto the other.
- **Done when:**
  - [ ] a mapping table is in the PR body: sections shared, only in the skill, only in the repository's SPEC
  - [ ] decision recorded: the repository's SPEC format stays, adopts a section, or follows the skill; `CLAUDE.md` "Layout" says which
- **Out of scope:** writing a SPEC for another plugin.

### check-backlog-ruled-out: Check backlog 0.2.0 on the next three unfinished tasks
- **Status:** blocked: waits until three sessions, in any repository using `backlog` 0.2.0 or later, leave a task unfinished after a failed approach or an owner decision
- **Cost:** low
- **Gain:** medium
- **Context:** spec `plugins/backlog/SPEC.md` R4. `backlog` 0.2.0 adds `Ruled out:` and asks a session ending unfinished to record failed
  approaches there and owner decisions in `Context`. Owner, 2026-11-24: observe it instead of an A/B
  (`casebook/provenance.md`, row `backlog` 0.2.0). Origin: `session_01RGXu8XnXTwy41PoZB1yopT`.
- **Next:** on each session that leaves a task unfinished, check its `BACKLOG.md` diff for the failed
  approach and the owner's decisions; list the repository, session id and result here.
- **Done when:**
  - [ ] three sessions checked, each listed here with its id and whether the task carried both
  - [ ] a miss reported to the owner, or the provenance row noted "observed 3/3"

### map-rules-to-cases: Tie each eval case to the rule it proves
- **Status:** ready
- **Cost:** medium
- **Gain:** high
- **Context:** `backlog` is out of this task: its rules map to requirements in `plugins/backlog/SPEC.md`, and ablations are out of its budget (owner, 2026-12-19). `casebook/retrospective.md` row 2026-11-26 (skill-gap): the `backlog` 0.3.0 cases came from the design doc's implementation notes, not from the `SKILL.md` rules; 3 of 6 new cases passed without the plugin at pilot; two with-arm fails were grader or fixture faults, found only by reading the runs; `test-rule-change` says "Graders are not checked". The row asks to explore in a separate session before deciding. Also NormandErwan/Claude `RETROSPECTIVE.md` row 2026-11-28 (skill-gap): a benchmark plan left four rules out of its grid and the owner learned it after the run; folded here (owner, 2026-12-01). Also NormandErwan/Claude `RETROSPECTIVE.md` rows 2026-12-09 (skill-gap, `write-documents` evals): a case failed on two rule versions and the agent recalibrated the grader's threshold, which had no recorded basis and contradicted the skill, instead of asking the owner; a new LLM grader went to a paid run unchecked and contradicted another grader of the same case ($0.64). Folded here (owner, 2026-12-11). Also NormandErwan/Claude `RETROSPECTIVE.md` row 2026-11-23 (skill-gap): an LLM grader with an escape path ("PASS if it names a new fact") passed 5/5 replies that called a fact from the case's own context new; only the hand read caught it. Folded here at that ledger's processing, 2026-12-18. Related: NormandErwan/Claude `plugin-eval-fidelity-gap` and `runner-rules-real-sessions` may change the default runner of `test-rule-change`; check their state before editing it.
- **Next:** on a plugin other than `backlog`, list its rules and red flags, then build an arm with one rule alone removed (`test-rule-change.py edit`) and run that rule's case against it.
- **Done when:**
  - [ ] the 2026-11-26 row decided (applied, changed or rejected), with the exploration's result
  - [ ] if applied: `test-rule-change` asks for the rule-to-case list, the single-rule ablation, and a grader check on a known pass and a known fail; plugin version bumped
  - [ ] `write-skill` (evaluating skills): a new or changed LLM grader is judged by hand on one passing and one failing sample, with its deciding sentence, before any scored run; a case failing on two rule versions has its grader checked (recorded basis, owner's intent) before a third, and a threshold with no recorded basis goes to the owner; a grader's escape path names what does not count (facts already in the case's context); plugin version bumped
  - [ ] the two 2026-12-09 grader rows and the 2026-11-23 escape-path row in NormandErwan/Claude read `applied - NormandErwan/claude-casebook PR#<n>`
- **Out of scope:** writing the missing `backlog` cases (`test-backlog-plugin`).

### test-backlog-plugin: Score every backlog case in one grouped run
- **Status:** ready
- **Blocked by:** backlog-task-critical-review, backlog-one-task-per-pr, backlog-next-vs-done-when, backlog-tracker-plan-question, compare-planning-vs-backlog, compare-incremental-vs-backlog-slicing
- **Cost:** medium
- **Gain:** high
- **Context:** spec `plugins/backlog/SPEC.md` `Testing strategy` (owner, 2026-12-19): one run once the plan's rule changes are merged, $5 for the whole plan, about $1.12 estimated for 18 cases with the skill and the 10 new ones without it. Replaces the earlier scope (a case per untested rule, 5 runs per arm), dropped for its cost. Blocked by the tasks that add rules, so one run covers them (owner, 2026-12-17). Requirements: all with a case.
- **Next:** pilot one case per arm with the `backlog` command of `EVALS.md`, then run every case once with the skill and the new cases once without it.
- **Done when:**
  - [ ] every case passes with the skill, a failing case re-run once before any conclusion
  - [ ] each new case fails without the skill, or its weakness is written in the spec's `Evidence` column
  - [ ] results and cost in the `backlog` row of `casebook/provenance.md`; total paid runs of the plan under $5
  - [ ] the spec's statuses and evidence updated
- **Out of scope:** Haiku; single-rule ablations (`map-rules-to-cases`); outcome-derived cases for other plugins (`outcome-labelled-cases`).

### calibrate-claude-md-with-context-engineering: Calibrate CLAUDE.md once with context-engineering
- **Status:** ready
- **Cost:** medium
- **Gain:** high
- **Context:** Origin: session_01RGXu8aDaQ2B2iSwPPByzmL; owner, 2026-12-19: where an installed skill of addyosmani/agent-skills overlaps an element of this repository, study the likenesses and differences in depth, here, before choosing. Owner: useful once to calibrate `CLAUDE.md`, not to keep installed. Not done with this skill so far: `grep` finds no use of it in the repository; the instruction audits already run are `/doctor prompt-audit` (2026-11-03, PR #5, per `first-maintenance-pass`) and `docs/research/2026-11-02--instruction-maintenance.md`.
- **Next:** read the skill's rules-file section from upstream (do not add it to `skills.txt`), compare it with `CLAUDE.md` and the research note, and list what it adds beyond them.
- **Done when:**
  - [ ] findings that the earlier audits did not already make are listed in the PR body
  - [ ] each finding kept becomes a change to `CLAUDE.md` with `test-rule-change` evidence, or a `casebook/retrospective.md` row
- **Out of scope:** installing the skill.

### compare-casebook-hook: Compare casebook with and without its SessionStart hook
- **Status:** ready
- **Blocked by:** run-casebook-evals
- **Cost:** high
- **Gain:** high
- **Context:** `EVALS.md` section "D1" describes the run: the `d1` cases against a copy of `plugins/casebook` without `hooks/`. It answers whether the hook earns its context cost in every session (`METHOD.md` principles).
- **Next:** build the no-hook copy and run the `d1` tag with the `EVALS.md` commands, pilot first.
- **Done when:**
  - [ ] Both arms scored at 5 runs per arm, results and cost in the `casebook` hook's provenance row
  - [ ] Hook kept, changed or removed according to the result, through `test-rule-change`
- **Out of scope:** multi-turn corrections via `context.history_file`.

### first-maintenance-pass: Run the first maintenance pass
- **Status:** blocked: due 2027-02-03, or earlier if a new model generation ships
- **Cost:** high
- **Gain:** high
- **Context:** `log-rule-incident` "Maintenance pass" (PR#10): on each new model generation and every three months, `/doctor prompt-audit` per plugin, then on the repository; each finding kept becomes a `retrospective.md` row. The last audits ran 2026-11-03 (PR #5), so the next pass is due by 2027-02-03, or earlier if a new model generation ships.
- **Next:** on the due date, run the audit on each plugin under `plugins/`, then on `.`.
- **Done when:**
  - [ ] every kept finding filed as a row in `casebook/retrospective.md`
  - [ ] this task's due date moved three months on, rather than the task deleted

### recheck-write-hook-behaviours: Re-check write-hook's observed hook behaviours on current Claude Code
- **Status:** ready
- **Cost:** medium
- **Gain:** medium
- **Context:** `plugins/write-hook/skills/write-hook/SKILL.md` states hook behaviours "observed in Claude Code web sessions, 2026-08-22 and 2026-08-23" with no Claude Code version; `transcripts/red-s2.md` disagrees on `additionalContext` for `Stop`. Retrospective row 2026-11-03 "A skill's central claim about harness behaviour carries an observation date but no harness version". Also NormandErwan/Claude `RETROSPECTIVE.md` row 2026-11-25 (tool-blocked): a hook added to `.claude/settings.json` mid-session did not run in that session, so its live test needed a fresh process; "Before shipping a hook" only feeds stdin by hand (folded here, 2026-12-05).
- **Next:** in a web session, run one minimal hook per event in the skill's table and record what reaches the model; also add a hook mid-session and record whether it runs before a restart.
- **Done when:**
  - [ ] each table row confirmed or corrected, with the Claude Code version next to the date
  - [ ] the `Stop` row notes that `last_assistant_message` was an earlier turn's on a turn ended without text, fixed in Claude Code 2.1.339 ([changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md#21339), ticked in NormandErwan/Claude#172, 2026-12-10)
  - [ ] `red-s2.md` disagreement resolved, plugin version bumped
  - [ ] mid-session hook behaviour recorded; if it does not run, "Before shipping a hook" adds a live run in a fresh process (headless `claude -p` from the repo root, subagent case included)
  - [ ] the retrospective rows read `applied` with this PR (NormandErwan/Claude's in a PR on that repo)

### run-casebook-evals: Run the casebook evals and decide its marketplace entry
- **Status:** ready
- **Cost:** medium
- **Gain:** medium
- **Context:** `plugins/casebook/evals/` has 2 cases (`correction-files-row`, `control-no-correction`), written and load-checked, never scored (`EVALS.md`). Retrospective row 2026-11-03 "An eval case grades a file the agent must write while the case grants no tool that writes files" asks for a pilot first; `EVALS.md` now passes `--allow-tools Write Edit`. A plugin enters the marketplace only once its evals pass (`CLAUDE.md`).
- **Next:** pilot one run per arm with the `EVALS.md` command and check that the no-plugin arm does not list the skill and that the correction case can write `casebook/retrospective.md`.
- **Done when:**
  - [ ] Pilot then full run (5 runs per arm, `claude-sonnet-5-5`) recorded in a `casebook/provenance.md` row, with cost
  - [ ] The Write-grant retrospective row is decided
  - [ ] `casebook` listed in `.claude-plugin/marketplace.json` if the evals pass, or the reason it is not in the provenance row
- **Out of scope:** the hook-versus-no-hook comparison (next task).

### run-prevent-drift-evals: Run the prevent-drift evals
- **Status:** ready
- **Cost:** medium
- **Gain:** medium
- **Context:** `plugins/prevent-drift/evals/` has 2 cases (`drifted-copies`, `restate-config`), never scored (`EVALS.md`).
- **Next:** pilot one run per arm with `claude plugin eval plugins/prevent-drift --max-cost-usd <cap>`.
- **Done when:**
  - [ ] Pilot then full run recorded in a `casebook/provenance.md` row, with cost
  - [ ] `prevent-drift` listed in `.claude-plugin/marketplace.json` if the evals pass, or the reason it is not in the row

### move-write-skill-evals: Move write-skill's eval procedure to claude plugin eval
- **Status:** ready
- **Cost:** medium
- **Gain:** medium
- **Context:** `plugins/write-skill/skills/write-skill/evaluating-skills-with-subagents.md` ("Isolate the arms") still runs each arm with headless `claude -p`, while `test-rule-change` and the write-prompt rebuild already use `claude plugin eval` (no-plugin arm, `--runs`, `--judge-model`, `--max-cost-usd`). Retrospective row 2026-11-01 "An eval procedure prescribes a hand-built harness". Untested: whether `claude plugin eval` keeps the isolation the file requires (no ancestor `CLAUDE.md`, no synced same-named skill) and covers the subagent-pressure scenarios. Overlaps NormandErwan/Claude `runner-rules-real-sessions` (blocked by `plugin-eval-fidelity-gap`), which picks the runner for the same files (`CONTRIBUTING.md` step 2, `test-rule-change`, `write-skill`): read its state first and keep both choices the same.
- **Next:** pilot one pressure case under `claude plugin eval` with a probe that quotes an arm-specific passage; check no ancestor `CLAUDE.md` loads.
- **Done when:**
  - [ ] the file runs arms with `claude plugin eval`, `claude -p` kept as the fallback for what it cannot cover, plugin version bumped
  - [ ] NormandErwan/Claude `CONTRIBUTING.md` Testing step 2 points to the same runner
  - [ ] the retrospective row reads `applied` with this PR

### reconcile-persuasion-unhobbling: Reconcile write-prompt's persuasion advice with harness unhobbling
- **Status:** ready
- **Cost:** medium
- **Gain:** medium
- **Context:** owner ticked it in NormandErwan/Claude#172 (Claude watch, 2026-12-10). [Unhobbling agent harnesses](https://claude.dev/blog/unhobbling-agent-harnesses) (claude.dev, 2026-12-08) lists harness patterns to drop as models improve: IMPORTANT/MUST boosters, verification rituals, scripted reasoning, forced sub-agent delegation, outdated fixed-process rules. It gives the reason instead of the booster, and ships `prompt-audit` and `harness-audit` (added to `anthropics/skills` on 2026-12-04). `plugins/write-prompt/skills/write-prompt/references/persuasion-principles.md` recommends Authority + Commitment framing for discipline-enforcing rules. Related: `reword-write-skill-musts` (the same question for `write-skill`).
- **Next:** read the post and both audit skills, then list where `persuasion-principles.md` and the post disagree, each with the evidence behind each side.
- **Done when:**
  - [ ] `persuasion-principles.md` agrees with the post, or states why it differs, plugin version bumped, evidence per `test-rule-change`
  - [ ] `prompt-audit` run on NormandErwan/Claude `CLAUDE.md`, each kept finding filed as a row in that repo's `RETROSPECTIVE.md`
- **Out of scope:** rewording `write-skill` (`reword-write-skill-musts`).

### pilot-trace-no-cost-cap: Keep the pilot's trace and bound paid runs by a hidden time limit
- **Status:** ready
- **Cost:** medium
- **Gain:** medium
- **Context:** two NormandErwan/Claude `RETROSPECTIVE.md` rows of 2026-11-23, accepted at that ledger's processing on 2026-12-18. New-preference: the owner wants no cost cap on paid runs, since a cap the agent can read changed its replies (all 5 runs of the drift probe's T6 cited the budget); bound each run by a time limit the agent does not see instead. Skill-gap: `test-rule-change.py preflight` writes the pilot's result JSON in a `TemporaryDirectory` (`check_pilot`), so its reply and trace are gone and the pilot cannot show the setup works (a 26 s pilot at $0.28 could not be read; NormandErwan/Claude task `verify-sources-not-firing`, Ruled out). Today `run` refuses a paid run without `--max-cost-usd`, and `preflight` caps its pilot at $1.
- **Next:** check in `claude plugin eval --help` and its case format whether a per-run time limit exists that the agent does not see; then make `preflight` keep the pilot's result JSON at a named path, print that path, the trace path and the reply's last lines.
- **Done when:**
  - [ ] `preflight` leaves the pilot's result JSON and trace on disk and prints their paths and the reply's last lines
  - [ ] `run` no longer requires `--max-cost-usd`; each run is bounded by a time limit the agent does not see, or the owner's decision if `claude plugin eval` offers none
  - [ ] `test-rule-change` `SKILL.md` steps 4-5 and its table match the script; `scripts/test_cli.py` passes; plugin version bumped
  - [ ] the two 2026-11-23 rows in NormandErwan/Claude read `applied - NormandErwan/claude-casebook PR#<n>`

### skill-background-false: Document the background frontmatter key in write-skill
- **Status:** ready
- **Cost:** low
- **Gain:** low
- **Context:** owner ticked it in NormandErwan/Claude#172 (Claude watch, 2026-12-10). Since Claude Code [2.1.337](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md#21337), Desktop, cloud and Remote Control sessions offer "Run in background" for a running skill; `background: false` in the frontmatter keeps it in the conversation. `plugins/write-skill/skills/write-skill/references/schemas.md` does not name the key. A skill that questions the user breaks when sent to the background; `interview-me` is one, but it comes from `addyosmani/agent-skills` (NormandErwan/Claude `skills.txt`), so setting the key there means a fork or an upstream PR.
- **Next:** check the key in the Claude Code docs and changelog, then add it to `schemas.md` with when to set it.
- **Done when:**
  - [ ] `schemas.md` documents `background`, with its source and version, plugin version bumped
  - [ ] every skill in this repository that asks the user questions is checked and carries `background: false` where it needs it
- **Out of scope:** forking `interview-me` (an owner decision for NormandErwan/Claude).

### backlog-next-vs-done-when: Let Done when win over a conflicting Next
- **Status:** ready
- **Cost:** low
- **Gain:** low
- **Context:** spec `plugins/backlog/SPEC.md` R7, incident I2. NormandErwan/Claude `RETROSPECTIVE.md` row 2026-11-27 (skill-gap): a task's `Next` asked for a two-line summary of a linked note while its `Done when` said "links the design note instead of restating it"; the session followed `Next`. Owner accepted, 2026-12-01.
- **Next:** in `backlog` "Work a task", add: `Next` conflicts with `Done when` -> `Done when` wins, say so in one line; bump the plugin version; write a case for I2, run only in `test-backlog-plugin`; update R7 in the spec in the same PR.
- **Done when:**
  - [ ] the rule is in `backlog`, with a case for I2 under `plugins/backlog/evals/` (scored in `test-backlog-plugin`)
  - [ ] the spec's R7 row names the new rule and case, status `unverified` until `test-backlog-plugin`
  - [ ] the 2026-11-27 row on `Next` against `Done when` in NormandErwan/Claude reads `applied - PR#<n>`

### backlog-tracker-plan-question: Ask how an issue tracker groups plans
- **Status:** ready
- **Cost:** low
- **Gain:** low
- **Context:** spec `plugins/backlog/SPEC.md` R3 and R11, incident I4. NormandErwan/Claude `RETROSPECTIVE.md` row 2026-11-30 (fact-corrected, skill-gap). `backlog` 0.3.0 already closes a finished task's issue and maps a plan to the grouping named on the `Tracker` line; what is missing is the first-use question when `Tracker` names GitHub issues: (a) parent issue with sub-issues (default: native progress, agents can maintain it through sub-issue tools), (b) GitHub Project (no agent tool to create or update it), (c) milestones (release- and date-oriented). The owner chose (a) for NormandErwan/UnityXrefMaps. Owner accepted, 2026-12-01.
- **Next:** add the question with those options and default to the `Conventions` first-use questions; bump the version; write a case for I4, run only in `test-backlog-plugin`; update R3 and R11 in the spec in the same PR.
- **Done when:**
  - [ ] first use with GitHub issues as tracker asks how plans are grouped, (a) as default, with a case for I4 (scored in `test-backlog-plugin`)
  - [ ] the spec's R3 and R11 rows name the new rule and case, status `unverified` until `test-backlog-plugin`
  - [ ] the 2026-11-30 row in NormandErwan/Claude reads `applied - PR#<n>`

### cost-as-limit-share: Express A/B test cost estimates as a share of the subscription limit
- **Status:** needs owner: whether any conversion is reliable enough to report (owner parked it 2026-11-24)
- **Cost:** low
- **Gain:** low
- **Context:** `test-rule-change` step 5 and `test-rule-change.py` report cost in USD (`--max-cost-usd`, compare table), which says little to a Pro subscriber whose limit is a 5-hour window. Owner measurement: resuming a 300k-token session on Opus moved the 5-hour gauge from 0 to 5%, about 6M tokens per window. Three reasons it does not convert as is: the gauge rounds (4.5-5.5% gives 5.5-6.7M); usage depends on model, message length and effort ([support article](https://support.claude.com/en/articles/11647753-how-do-usage-and-length-limits-work)), and evals often run Haiku; a resume is uncached input, while an eval run is mostly cache reads, whose weight is unknown.
- **Next:** option kept on 2026-11-24 if resumed: sum tokens per run from the eval's `trace.jsonl`, divide by an owner-calibrated tokens-per-window rate per model, print "about X% of the 5-hour window" next to the USD figure. Ask the owner for a Haiku rate first.
- **Done when:**
  - [ ] the owner decides to build it or drops the task
  - [ ] if built: `test-rule-change.py` prints the estimate after the pilot, step 5 of `SKILL.md` asks to state it, plugin version bumped
- **Out of scope:** removing `--max-cost-usd`: it stays the only hard cap `plugin eval` offers.

### strengthen-prevent-drift-trigger: Make prevent-drift fire on a summary of a linked source
- **Status:** ready
- **Blocked by:** run-prevent-drift-evals
- **Cost:** high
- **Gain:** medium
- **Context:** NormandErwan/Claude `RETROSPECTIVE.md` row 2026-11-27 (new-preference, skill-gap): a README section paraphrased how a mechanism works although it linked the design note that explains it; `prevent-drift` 1.2.1 did not fire, though its description names "writing ... a README". Owner, 2026-12-01: it does not fire often enough and is to be strengthened.
- **Next:** collect the missed cases (this one, others the owner recalls), write should-fire and should-not-fire trigger cases, and measure the current description before rewording it (`write-skill` trigger testing).
- **Done when:**
  - [ ] a reworded description fires on the should-fire cases with no added false fires, measured against 1.2.1
  - [ ] the 2026-11-27 row in NormandErwan/Claude reads `applied - PR#<n>`

### run-find-cause-evals: Run the find-cause evals
- **Status:** ready
- **Cost:** high
- **Gain:** medium
- **Context:** `plugins/find-cause/evals/` has 2 cases (`recurring-ci-break`, `control-single-bug`), never scored (`EVALS.md`). Over ~100 agent runs, launch from a fresh session: retrospective row 2026-11-02 on the shared usage quota.
- **Next:** pilot one run per arm with `claude plugin eval plugins/find-cause --max-cost-usd <cap>`.
- **Done when:**
  - [ ] Pilot then full run recorded in a `casebook/provenance.md` row, with cost
  - [ ] `find-cause` listed in `.claude-plugin/marketplace.json` if the evals pass, or the reason it is not in the row

### write-skill-benchmark-rules: Version, report and model rules for skill benchmarks
- **Status:** ready
- **Cost:** high
- **Gain:** medium
- **Context:** NormandErwan/Claude `RETROSPECTIVE.md` rows 2026-11-28, accepted by the owner on 2026-12-01: (1) a skill under development starts at 0.1.0 and bumps the minor per tested version, 1.0.0 marks its release (replaces `write-skill` "New skill starts at 1.0.0"; plugins here already ship 0.x); (2) a benchmark result for the owner gives one table per success criterion (value, threshold, verdict), then one line per subagent, then the decision with options, per-run detail in a file only; (3) an exploratory run uses Sonnet, a run that decides a success criterion or a merge uses Opus; (4) a skill's rules name a role ("the repository's own rules", "a skill for the genre"), never a file or skill of the repository it was written in. The row "test plan lists the rules its grid leaves out" folds into `map-rules-to-cases`. Owner, 2026-12-01: also show potential users of the skill what it does and the approach behind it, the casebook one (incidents, tests, measures, evidence), next to similar existing skills.
- **Next:** edit `write-skill` with the four rules, bump the version, evidence per `test-rule-change`; then present it to potential users in `README.md` (its row, or a section linking `METHOD.md`), compared with similar skills found by a search, not from memory.
- **Done when:**
  - [ ] the four rules are in `write-skill`
  - [ ] `README.md` shows what `write-skill` does and its incident, test, measure and evidence approach, next to similar existing skills
  - [ ] the four 2026-11-28 rows in NormandErwan/Claude read `applied - PR#<n>`

### run-write-hook-evals: Run the write-hook evals
- **Status:** ready
- **Cost:** high
- **Gain:** medium
- **Context:** `plugins/write-hook/evals/` has 5 pressure/control cases and 19 trigger cases, never scored (`EVALS.md`). Trigger cases run with `--ablation none`. Over ~100 agent runs, launch from a fresh session (retrospective row 2026-11-02 on the usage quota).
- **Next:** pilot one run per arm of the `pressure` and `control` tags with the `EVALS.md` command.
- **Done when:**
  - [ ] Pilot then full runs of both suites recorded in a `casebook/provenance.md` row, with cost
  - [ ] `write-hook` listed in `.claude-plugin/marketplace.json` if the evals pass, or the reason it is not in the row
- **Out of scope:** re-checking the harness claim dated 2026-08 (its own retrospective row).

### run-write-skill-evals: Run the write-skill evals
- **Status:** ready
- **Cost:** high
- **Gain:** medium
- **Context:** `plugins/write-skill/evals/` has 3 quality, 3 pressure and 12 trigger cases, never scored (`EVALS.md`). Two retrospective rows of 2026-11-03 plan to re-run `pressure-a1`..`a3` after rewording the skill: this run is their baseline. Launch from a fresh session if over ~100 agent runs.
- **Next:** pilot one run per arm of the `pressure` and `quality` tags.
- **Done when:**
  - [ ] Pilot then full runs of all three suites recorded in a `casebook/provenance.md` row, with cost
  - [ ] `write-skill` listed in `.claude-plugin/marketplace.json` if the evals pass, or the reason it is not in the row

### reword-write-skill-musts: Reword write-skill's emphatic lines and its no-exception test rule
- **Status:** ready
- **Blocked by:** run-write-skill-evals
- **Cost:** high
- **Gain:** medium
- **Context:** two retrospective rows of 2026-11-03. `write-skill` keeps inherited `REQUIRED BACKGROUND: You MUST` lines, and `cso-guide.md` shows `You MUST` as the good form; current models over-apply that register (hypothesis, `code.claude.com/docs/en/best-practices`). Its "no skill without a failing test first, no exceptions" contradicts `test-rule-change`'s table (observe a narrow rule, waive with a reason); its evidence dates from Sonnet 4.6.
- **Next:** take the "Run the write-skill evals" baseline, then rewrite the lines in plain case with their reason and align the test rule with `test-rule-change`.
- **Done when:**
  - [ ] no unexplained MUST/REQUIRED left in `plugins/write-skill`, `cso-guide.md` examples included
  - [ ] the test rule matches `test-rule-change`, re-tested on Opus 5.5
  - [ ] `pressure-a1`..`a3` re-run against the baseline, results in the `write-skill` provenance row
  - [ ] both retrospective rows read `applied` with this PR

### outcome-labelled-cases: Label rule-change eval cases from later outcomes
- **Status:** ready
- **Cost:** high
- **Gain:** medium
- **Context:** owner ticked it in NormandErwan/Claude#172 (Claude watch, 2026-12-10). [Our PRs doubled every 45 days](https://claude.dev/blog/our-prs-doubled-every-45-days) (claude.dev, 2026-12-08): Anthropic builds its code-review eval from real outcomes (incidents, reverts, fix-forwards, failed canaries) rather than from review comments. Here, cases are written from the rule and graded on the reply alone (`EVALS.md`, `test-rule-change`). The repository's outcomes are `casebook/retrospective.md` rows, reverts and follow-up fixes.
- **Next:** list the outcomes recorded since 2026-11-01 (retrospective rows, reverted or fixed-forward commits) and check which existing cases, if any, would have caught each one.
- **Done when:**
  - [ ] `EVALS.md` says how a case is drawn from an outcome (the row or commit it came from, linked in the case)
  - [ ] at least one case derived that way, for an outcome no current case covers
- **Out of scope:** tying cases to rules (`map-rules-to-cases`).
