# review-plan-branches: Decide whether each plan keeps its own branch
- **Status:** blocked: waits for two plans merged through their branch, one of them open for more than a week, or 2027-02-28
- **Cost:** low
- **Gain:** medium
- **Context:** owner, 2026-12-26 (#99, `CLAUDE.md` "Branches and merges"): one branch per plan, against a recommendation to limit it to tasks that ship together; user: "On verra si on ajuste". Risk noted then: a plan that waits weeks diverges from `main`, and the backlog on `main` goes stale. NormandErwan/Claude adopted the same rule (its `RETROSPECTIVE.md`, `test-run` row of 2026-12-26, same horizon): review both together.
- **Next:** count, over the merged plans of both repositories: the conflicts resolved, the sessions misled by a stale backlog, and the plans that reached `main` as one merge commit.
- **Done when:**
  - [ ] the owner has kept the rule, or limited the branch to tasks that ship together (recommended if there was any conflict or misled session)
  - [ ] rule changed -> in both repositories
  - [ ] the `test-run` row of NormandErwan/Claude has its outcome
