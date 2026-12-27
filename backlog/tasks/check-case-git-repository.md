# check-case-git-repository: Warn when an eval case has no git repository of its own
- **Status:** ready
- **Cost:** low
- **Gain:** medium
- **Context:** `claude plugin eval` runs a case inside a git repository of its own, rooted in the parent folder. When Bash is granted and the case's scaffold creates no repository, the agent finds that one, and its reply can mention it: seen in three pilots of 2026-12-23 (`costs.md` of NormandErwan/claude-traces). Those three scaffolds are fixed. Most other cases of `plugins/backlog/evals/` have the same gap.
- **Next:** write the failing test: with Bash granted, `ab-test-instructions.py preflight` warns when a case's scaffold leaves no `.git` in its workspace.
- **Done when:**
  - [ ] `preflight` names the piloted case when it has no repository of its own and Bash is granted
  - [ ] each case of `plugins/backlog/evals/` that needs git creates its repository
