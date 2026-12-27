# move-write-skill-evals: Move write-skill's eval procedure to claude plugin eval
- **Status:** ready
- **Cost:** medium
- **Gain:** medium
- **Context:** `plugins/write-skill/skills/write-skill/evaluating-skills-with-subagents.md` ("Isolate the arms") still runs each arm with headless `claude -p`, while `ab-test-instructions` and the write-prompt rebuild already use `claude plugin eval` (no-plugin arm, `--runs`, `--judge-model`, `--max-cost-usd`). Retrospective row 2026-11-01 "An eval procedure prescribes a hand-built harness". Untested: whether `claude plugin eval` keeps the isolation the file requires (no ancestor `CLAUDE.md`, no synced same-named skill) and covers the subagent-pressure scenarios. Overlaps NormandErwan/Claude `runner-rules-real-sessions` (blocked by `plugin-eval-fidelity-gap`), which picks the runner for the same files (`CONTRIBUTING.md` step 2, `ab-test-instructions`, `write-skill`): read its state first and keep both choices the same.
- **Next:** pilot one pressure case under `claude plugin eval` with a probe that quotes an arm-specific passage; check no ancestor `CLAUDE.md` loads.
- **Done when:**
  - [ ] the file runs arms with `claude plugin eval`, `claude -p` kept as the fallback for what it cannot cover, plugin version bumped
  - [ ] NormandErwan/Claude `CONTRIBUTING.md` Testing step 2 points to the same runner
  - [ ] the retrospective row reads `applied` with this PR
