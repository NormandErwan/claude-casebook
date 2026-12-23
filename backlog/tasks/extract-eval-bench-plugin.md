# extract-eval-bench-plugin: Move the eval bench to its own plugin
- **Status:** needs owner: what the plugin holds, the whole bench (recommended) or the hook alone
- **Blocked by:** guard-eval-runs
- **Cost:** low
- **Gain:** medium
- **Context:** owner, 2026-12-23: these guards become a dedicated plugin, since they can serve independently of the rest of this repository. Whole bench: the `test-rule-change` skill, its script (traces and launch guards) and the hook of `guard-eval-compare-hook`. Hook alone: smaller, but it sends to a script that may not be installed.
- **Next:** list what cites `test-rule-change` in both repositories (`casebook` skills, `METHOD.md`, `CLAUDE.md`, NormandErwan/Claude `skills-lock.json` and docs), then propose the plugin's name and the move.
- **Done when:**
  - [ ] the plugin installs and works with no other plugin of this repository
  - [ ] no citation of the old location is left in either repository, and NormandErwan/Claude installs the skill from its new place
