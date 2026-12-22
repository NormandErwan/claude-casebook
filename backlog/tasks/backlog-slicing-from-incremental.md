# backlog-slicing-from-incremental: Bring backlog's task slicing closer to incremental-implementation
- **Status:** blocked: waits for an incident where tasks split from one task collided on a file, version or provenance row
- **Cost:** low
- **Gain:** high
- **Context:** owner, 2026-12-20, on PR #45 (which concluded "neither"): "ce serait bien essayer d'approcher le mécanisme de découpage de tâche du skill incremental-implementation, qui semble être plus pertinent que celui de backlog, vu les résultats". PR #45's try on `write-skill-benchmark-rules`: the skill's strategies (risk-first, contract first as "slice 0", grouping by edited file with the dependency stated) turned four colliding PRs into two; observed gap: tasks split from one task collide on the same file, plugin version or provenance row. Requirements: R4 (a new one only with the owner's agreement, spec `Boundaries`). Owner, 2026-12-20: out of 0.6.0 and of every plan (option C): no incident; `incremental-implementation` holds no grouping rule (only contract-first and risk-first, and `backlog` `Priority` already has risk first), so the gap is a new rule, to take up on a real collision.
- **Next:** list the slicing rules of `incremental-implementation` that `backlog` "Plan a goal" and its split triggers lack (risk-first slice, contract first, each part merges alone, grouping by shared file or version); propose the wording to the owner before editing; then write a case from the `write-skill-benchmark-rules` split that fails without the rule. `CHANGELOG.md` line under `Unreleased`.
- **Done when:**
  - [ ] the owner approved the rules taken; they are in `SKILL.md` with a case scored in `test-backlog-0-6-0`
  - [ ] the spec names the requirement and case
- **Out of scope:** `incremental-implementation`'s implementation rules (one concern per commit, compilable steps).
