# install-bench-in-claude: Install the eval bench in NormandErwan/Claude
- **Status:** ready
- **Cost:** low
- **Gain:** medium
- **Context:** NormandErwan/Claude did not install `test-rule-change` on 2026-12-23, so a paid eval typed by hand there is not blocked. Installing the skill does not install its hook: the repository's `.claude/settings.json` needs an entry too. The skill is now `ab-test-instructions`, in `plugins/ab-test-instructions/skills/ab-test-instructions/` here; its hook entries are in `plugins/ab-test-instructions/hooks/hooks.json`. The tag to lock is `ab-test-instructions--v0.15.0`; `SKILLS.md` "Locked skills" there gives the procedure. The lock also installs the skill in every repository that uses it, but not the hook. Seen on 2026-12-27: `CONTRIBUTING.md`, `docs/publication-threshold.md` (its link to the old skill is dead) and five backlog tasks there cite `test-rule-change`; dated reports and ledger rows keep the old name. Since 2026-12-27 the plugin is also on the owner's claude.ai account: in a cloud session on another repository, the skill loaded and the hook blocked a paid eval. So a lock could load the skill twice in the owner's cloud sessions; whether it is still wanted, and for which sessions, is the owner's to decide first.
- **Next:** ask the owner whether the lock is still wanted beside the plugin of their account. Then, in NormandErwan/Claude, read `CONTRIBUTING.md`, then list what cites `test-rule-change`.
- **Done when:**
  - [ ] the `ab-test-instructions` skill is in the `skills-lock.json` of NormandErwan/Claude, from its new place
  - [ ] a paid `claude plugin eval` typed by hand is blocked there
  - [ ] no citation of the old location is left there
