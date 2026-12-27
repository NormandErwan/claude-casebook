# control-case-rule: Decide whether the bench asks for a control case
- **Status:** blocked: waits for a second incident, or the version after the first published `ab-test-instructions`
- **Cost:** low
- **Gain:** low
- **Context:** a rule that adds a question or a stop can fire where it should not. In `casebook/retrospective.md` (2026-12-21, "A rule change introduces a regression the old wording did not have"), only another case caught it. `ab-test-instructions` does not ask for such a control. Owner, 2026-12-26: not in the first published version, kept here for a possible later one.
- **Next:** look for a second incident in the ledgers, then draft the rule: a change that adds a question or a stop -> one case where its trigger is absent.
- **Done when:**
  - [ ] the owner has decided, on the incidents found
  - [ ] rule adopted -> in `SKILL.md`, and in the rule-to-case list of `plugins/ab-test-instructions/SPEC.md`
