# extract-eval-bench-plugin: Move the eval bench to its own plugin
- **Status:** ready
- **Cost:** low
- **Gain:** medium
- **Context:** owner, 2026-12-23: these guards become a dedicated plugin, since they can serve independently of the rest of this repository. The owner chose the whole bench: the `test-rule-change` skill, its script (traces and launch guards) and the hook that blocks hand-typed paid evals. The hook alone would send to a script that may not be installed. The hook is `check-eval-launch.py`, beside the script in the skill's `scripts/`: it moves with the skill, and `casebook`'s `hooks/hooks.json` and this repository's `.claude/settings.json` hold its two entries. NormandErwan/Claude does not install `test-rule-change` today, so a paid eval typed by hand there is not blocked: once the skill is in its `skills-lock.json`, its `.claude/settings.json` needs an entry too.
- **Next:** list what cites `test-rule-change` in both repositories (`casebook` skills, `METHOD.md`, `CLAUDE.md`, NormandErwan/Claude `skills-lock.json` and docs), then propose the plugin's name and the move.
- **Done when:**
  - [ ] the plugin installs and works with no other plugin of this repository
  - [ ] no citation of the old location is left in either repository, and NormandErwan/Claude installs the skill from its new place
