# reconcile-persuasion-unhobbling: Reconcile write-prompt's persuasion advice with harness unhobbling
- **Status:** ready
- **Blocked by:** write-prompt-spec
- **Cost:** medium
- **Gain:** medium
- **Context:** owner ticked it in NormandErwan/Claude#172 (Claude watch, 2026-12-10). [Unhobbling agent harnesses](https://claude.dev/blog/unhobbling-agent-harnesses) (claude.dev, 2026-12-08) lists harness patterns to drop as models improve: IMPORTANT/MUST boosters, verification rituals, scripted reasoning, forced sub-agent delegation, outdated fixed-process rules. It gives the reason instead of the booster, and ships `prompt-audit` and `harness-audit` (added to `anthropics/skills` on 2026-12-04). `plugins/write-prompt/skills/write-prompt/references/persuasion-principles.md` recommends Authority + Commitment framing for discipline-enforcing rules. Running `prompt-audit` on NormandErwan/Claude `CLAUDE.md` is that repo's task `audit-claude-md`. Related: `reword-write-skill-musts` (the same question for `write-skill`).
- **Next:** read the post and both audit skills, then list where `persuasion-principles.md` and the post disagree, each with the evidence behind each side.
- **Done when:**
  - [ ] `persuasion-principles.md` agrees with the post, or states why it differs, plugin version bumped, evidence per `ab-test-instructions`
- **Out of scope:** rewording `write-skill` (`reword-write-skill-musts`).
