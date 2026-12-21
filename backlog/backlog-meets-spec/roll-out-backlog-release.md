# roll-out-backlog-release: Roll out the scored backlog release to the repositories using it
- **Status:** blocked: NormandErwan/Claude `install-pinned-release` (step 2 installs 0.5.0)
- **Cost:** low
- **Gain:** high
- **Context:** owner, 2026-12-19: once the plan's rule tasks are merged and scored in one run, the new version is tried in real use in the other repositories using `backlog`; `observe-backlog-30-days` and `check-backlog-ruled-out` rely on it. Updating the plugin in those repositories is the owner's to do. Requirements: all. No repository installs `backlog` as a Claude Code plugin: NormandErwan/Claude lists it in its `skills.txt` (`NormandErwan/claude-casebook backlog ...`), and its SessionStart hook (`templates/hooks/install-skills.sh`) re-downloads it every session, with no version pin, from skills.sh first (`api_fetch`), falling back to `npx skills add`. On 2026-12-21 skills.sh served `backlog` 0.5.0 although `backlog--v0.6.0` was tagged, so steps 2, 4, 5 and 6 install 0.5.0 until NormandErwan/Claude task `install-pinned-release` lands. Blogpaper, UnityXrefMaps and Intelligence run that same installer from a fresh clone of NormandErwan/Claude, so they take the central `skills.txt` line. This repository edits the plugin in place. `claude plugin update` does not apply; the tag `backlog--v0.6.0` only marks the release (the install never reads it). `backlog` 0.6.0 is released (2026-12-21): the stack #62 to #54 merged into `feat/backlog-0-6-0`, which was squash-merged into `main` as `2da389d` (PR #53); the CI `tag` job created `backlog--v0.6.0` and its [release](https://github.com/NormandErwan/claude-casebook/releases/tag/backlog--v0.6.0). Hook timing: [hooks reference](https://code.claude.com/docs/en/hooks), `SessionStart` runs "when a session begins or resumes".
- **Next:** the owner runs the `Owner steps`.
- **Done when:**
  - [x] `Owner steps` written, one per repository, each with its exact command, `Check` and `Undo`; status `owner steps pending`
  - [ ] the owner confirms each repository runs the release; the roll-out date is written in `observe-backlog-30-days`
- **Owner steps:** in this order; step 1 is done (0.6.0 merged to `main` and tagged, 2026-12-21)
  1. Done 2026-12-21 (merge of the stack into `main` as PR #53). Confirm the tag: `git ls-remote --tags origin 'backlog--v*'`
     - Check: the output lists `refs/tags/backlog--v0.6.0`. The `tag` job of `.github/workflows/validate.yml` pushes it after the push to `main` (`<name>--v<version>`; `backlog` is in `.claude-plugin/marketplace.json`). Missing -> rerun that workflow with `workflow_dispatch` on `main`; do not tag by hand.
     - Undo: revert `2da389d` on `main`. The tag stays (never move a pushed tag); the next version gets a new tag.
  2. Blocked by NormandErwan/Claude `install-pinned-release` (skills.sh serves 0.5.0). Then NormandErwan/Claude: from its root, run the installer its SessionStart hook runs: `CLAUDE_PROJECT_DIR="$PWD" bash templates/hooks/install-skills.sh "$PWD/.claude"` (or just start a new session there)
     - Check: `grep -m1 '^version:' .claude/skills/backlog/SKILL.md` prints `version: 0.6.0`; the command's last line reads `skills.txt: N skills installed.`
     - Undo: the install has no pin, so revert `2da389d` on `main` and run the same command again; `.claude/skills/` is git-ignored and hook-owned, nothing to revert in the repository itself.
  3. NormandErwan/claude-casebook (this repository): the plugin is edited in place, no install: update the clone with `git pull`, on the branch that contains the merged stack
     - Check: `grep -m1 '^version:' plugins/backlog/skills/backlog/SKILL.md` prints `version: 0.6.0`
     - Undo: `git revert 2da389d`.
  4. NormandErwan/Blogpaper: from its root, run its SessionStart hook: `CLAUDE_PROJECT_DIR="$PWD" .claude/hooks/session-start.sh` (or start a new session). It clones NormandErwan/Claude and runs its installer, which reads the central `skills.txt`.
     - Check: `grep -m1 '^version:' .claude/skills/backlog/SKILL.md` prints `version: 0.6.0`
     - Undo: as step 2 (revert `2da389d` on `main`, run the command again); `.claude/skills/` is git-ignored.
  5. NormandErwan/UnityXrefMaps: from its root, run its SessionStart hook: `CLAUDE_PROJECT_DIR="$PWD" .claude/hooks/session-start.sh` (or start a new session). Same mechanism as Blogpaper.
     - Check: `grep -m1 '^version:' .claude/skills/backlog/SKILL.md` prints `version: 0.6.0`
     - Undo: as step 2.
  6. NormandErwan/Intelligence (private): from its root, run its SessionStart hook: `CLAUDE_PROJECT_DIR="$PWD" .claude/hooks/session-start.sh` (or start a new session). It installs from the central `skills.txt` of NormandErwan/Claude.
     - Check: `grep -m1 '^version:' .claude/skills/backlog/SKILL.md` prints `version: 0.6.0`
     - Undo: as step 2.
- **Out of scope:** fixing an incident met in use (a new task in this plan).
