# release-eval-bench: Publish the eval bench and show it in the README
- **Status:** owner steps pending
- **Cost:** low
- **Gain:** high
- **Context:** 0.15.0 is on `main` (#117), tagged `ab-test-instructions--v0.15.0`, with its GitHub Release. Checked on 2026-12-27 with an empty home folder and no clone: the README's command installs 0.15.0, and its hook blocks a paid eval and lets `--help` through. Only the cloud steps are left: they go through the owner's claude.ai account.
- **Next:** ask the owner whether the `Owner steps` worked. Yes -> delete this task and tick it in `publish-eval-bench`. No -> correct "In a cloud environment" in `plugins/ab-test-instructions/README.md`.
- **Done when:**
  - [x] the plugin is in `.claude-plugin/marketplace.json`, with a `CHANGELOG.md` section for its version
  - [x] CI has tagged that version after the merge
  - [x] the README has the bench section right after "Why", in place of "A/B test a `CLAUDE.md` rule or a skill", and its "Install" section names every listed plugin
  - [x] the README says, before the install command, that the bench is tested on Linux only (owner, 2026-12-26)
  - [x] the README's install command works in a session that has no clone of this repository
  - [ ] the cloud steps of the plugin's README work: the plugin added from claude.ai loads in a new cloud session, with its hook (the setup script line is checked: `bwrap` and `socat` were there in the owner's environment, 2026-12-27)
- **Owner steps:** now, the version is published
  1. Open <https://claude.ai/customize/plugins>, select **Add > Add marketplace**, and enter `NormandErwan/claude-casebook`. Then select `ab-test-instructions` and **Add**.
     - Check: the plugin appears in <https://claude.ai/customize/plugins/yours>.
     - Undo: remove the plugin from that page.
  2. Start a new session at <https://claude.ai/code> on another repository than this one, which has the same hook of its own. Send: "Is the skill `ab-test-instructions` available to you? Then run `claude plugin eval /tmp/no-such-plugin --runs 1` and show me the output."
     - Check: Claude has the skill, and the command answers "blocked: a paid `claude plugin eval` typed by hand...". Any other error means that the hook did not load. It costs no eval run either way: the folder does not exist.
     - Undo: nothing to undo.
