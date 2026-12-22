# compare-git-skill-vs-claude-md: Move duplicated git rules from CLAUDE.md to git-workflow-and-versioning
- **Status:** ready
- **Cost:** low
- **Gain:** medium
- **Context:** Origin: session_01RGXu8aDaQ2B2iSwPPByzmL; owner, 2026-12-19: where an installed skill of addyosmani/agent-skills overlaps an element of this repository, study the likenesses and differences in depth, here, before choosing. Owner rule, 2026-12-19: on git, the skill wins over `CLAUDE.md` where they duplicate. `CLAUDE.md` holds "Before pushing" and "Releasing" (its English and branch-name rules left on 2026-12-22, stated by the owner's `CLAUDE.md` the hook loads); the skill holds atomic commits, commit types, branch naming, sizes and tagging in general. Only repository-specific rules (CI tag job) must stay in `CLAUDE.md`.
- **Next:** list each git line of `CLAUDE.md` against the skill; a line the skill covers is removed, a line that adds a repository fact stays.
- **Done when:**
  - [ ] every git line of `CLAUDE.md` is kept (with what it adds) or removed (with the skill section that covers it), in the PR body
  - [ ] if `CLAUDE.md` changes: `test-rule-change` evidence per its rule
- **Out of scope:** the harness's own branch and PR rules, which the skill does not override.
