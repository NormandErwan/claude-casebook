# write-prompt-rule-style: Teach write-prompt the rule style and self-check the owner liked
- **Status:** ready
- **Blocked by:** write-prompt-spec
- **Cost:** high
- **Gain:** medium
- **Context:** owner, 2026-12-23: the final wording of `CLAUDE.md` "Reporting a backlog task" (PR #70) is the style wanted in every project, including those that import only a few skills. That wording did not come from `write-prompt` 2.2.0 alone: the first draft followed it, and was still longer and partly a copy of the `backlog` skill's opening (`5228250` in PR #70; its final text is in `837f07c`). The tightening came after the owner asked for a critical analysis. Same thing in PR #99 (`casebook/retrospective.md`, 2026-12-26): a `CLAUDE.md` section went from 309 words to about 100 once the owner asked, losing a copy of a `backlog` rule and three clauses with no incident; it counts for addition 2. Three additions to dig into:
  1. the `situation -> action` form: today "Rules an agent reads" asks for a trigger and an action, not for a form;
  2. a check before showing a drafted or changed rule: what another file already says, what the incident behind it does not justify, what can be cut; then show the revised version;
  3. a link to `prevent-drift`, or its core rule integrated (owner undecided).
- **Next:** compare the two drafts of PR #70 and name what each addition would have changed; then put point 3 to the owner. Link: one owner for the rule, but nothing happens where `prevent-drift` is not installed, and it is not in the marketplace. Integration: works alone, but copies a rule another skill owns. Check 2 already covers part of it.
- **Done when:**
  - [ ] each of the three additions is in `write-prompt`, or rejected with its reason in the `casebook/provenance.md` row
  - [ ] link or integration of `prevent-drift` decided by the owner
  - [ ] a rule-to-case list covers each rule added, with evidence per `ab-test-instructions`; one case starts from a draft that copies another file's rule, as PR #70's did
  - [ ] plugin version bumped, with its `CHANGELOG.md` lines, as the plan's versioning choice says
- **Out of scope:** the persuasion advice (`reconcile-persuasion-unhobbling`).
