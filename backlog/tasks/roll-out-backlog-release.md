# roll-out-backlog-release: Roll out the scored backlog release to the repositories using it
- **Status:** owner steps pending
- **Cost:** low
- **Gain:** high
- **Context:** owner, 2026-12-19: once the plan's rule tasks are merged and scored in one run, the new version is tried in real use in the other repositories using `backlog`; `observe-backlog-30-days` and `check-backlog-ruled-out` rely on it. Updating the plugin in those repositories is the owner's to do. Requirements: all. No repository installs `backlog` as a Claude Code plugin: NormandErwan/Claude locks it at a release tag in its `skills-lock.json`, and its SessionStart hook (`templates/hooks/install-skills.sh`) restores that lock every session. Intelligence runs that same installer from a fresh clone of NormandErwan/Claude. Blogpaper and UnityXrefMaps are left out: they no longer install skills (owner, 2026-12-22). This repository edits the plugin in place. `claude plugin update` does not apply; the lock entry names the tag `backlog--v0.6.0`. `backlog` 0.6.0 is released (2026-12-21): the stack #62 to #54 merged into `feat/backlog-0-6-0`, which was squash-merged into `main` as `2da389d` (PR #53); the CI `tag` job created `backlog--v0.6.0` and its [release](https://github.com/NormandErwan/claude-casebook/releases/tag/backlog--v0.6.0). Hook timing: [hooks reference](https://code.claude.com/docs/en/hooks), `SessionStart` runs "when a session begins or resumes". NormandErwan/Claude locks `backlog--v0.6.0` on its default branch (read at its `71fe282`, 2026-12-23). NormandErwan/Intelligence is still to be migrated, in another session (owner, 2026-12-23).
- **Next:** the owner runs the `Owner steps`.
- **Done when:**
  - [x] `Owner steps` written, one per repository, each with its exact command, `Check` and `Undo`; status `owner steps pending`
  - [ ] the owner confirms each repository runs the release; the roll-out date is written in `observe-backlog-30-days`
- **Owner steps:** in this order; step 1 is done (0.6.0 merged to `main` and tagged, 2026-12-21)
  1. Done 2026-12-21 (merge of the stack into `main` as PR #53). Confirm the tag: `git ls-remote --tags origin 'backlog--v*'`
     - Check: the output lists `refs/tags/backlog--v0.6.0`. The `tag` job of `.github/workflows/validate.yml` pushes it after the push to `main` (`<name>--v<version>`; `backlog` is in `.claude-plugin/marketplace.json`). Missing -> rerun that workflow with `workflow_dispatch` on `main`; do not tag by hand.
     - Undo: revert `2da389d` on `main`. The tag stays (never move a pushed tag); the next version gets a new tag.
  2. After the merge of NormandErwan/Claude#202, NormandErwan/Claude: from its root, run the installer its SessionStart hook runs: `CLAUDE_PROJECT_DIR="$PWD" bash templates/hooks/install-skills.sh "$PWD/.claude"` (or just start a new session there)
     - Check: `grep -m1 '^version:' .claude/skills/backlog/SKILL.md` prints `version: 0.6.0`; the command's last line reads `Skills: N installed.`
     - Undo: lock `backlog--v0.5.0` in `skills-lock.json` (its `SKILLS.md`, `Locked skills`) and run the same command again; `.claude/skills/` is git-ignored and hook-owned, nothing to revert in the repository itself.
  3. NormandErwan/claude-casebook (this repository): the plugin is edited in place, no install: update the clone with `git pull`, on the branch that contains the merged stack
     - Check: `grep -m1 '^version:' plugins/backlog/skills/backlog/SKILL.md` prints `version: 0.6.0`
     - Undo: `git revert 2da389d`.
  4. NormandErwan/Intelligence (private): from its root, run its SessionStart hook: `CLAUDE_PROJECT_DIR="$PWD" .claude/hooks/session-start.sh` (or start a new session). It restores the `skills-lock.json` of NormandErwan/Claude.
     - Check: `grep -m1 '^version:' .claude/skills/backlog/SKILL.md` prints `version: 0.6.0`
     - Undo: as step 2.
- **Out of scope:** fixing an incident met in use (a new task in this plan).
