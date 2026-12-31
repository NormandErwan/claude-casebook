# check-hook-text-limit: Refuse a CLAUDE.md too long for the bench to deliver
- **Status:** ready
- **Cost:** low
- **Gain:** medium
- **Context:** Claude Code cuts what a hook prints at [10,000 characters](https://code.claude.com/docs/en/hooks), and gives the agent the start of the text and a file path. The bench shows a `CLAUDE.md` through a hook. On 2026-12-31, a text of 19,700 characters was cut, and `preflight` still printed "arm CLAUDE.md reached the session, whole": `check_session` reads what the hook printed, not what the agent received ([test plan](../../docs/evidence/2026-12-31-vague-rule-claude-md/test-plan.md#changed-after-the-first-pilots-before-any-other-run)). No earlier result kept in `claude-traces` is affected.
- **Next:** read the exact limit in the documentation, then write a failing test for `build` with a text over it.
- **Done when:**
  - [ ] `build` and `preflight` refuse a longer text, name the limit, and say what to do: shorten it, or use `claude -p`
  - [ ] the skill and its changelog say so
