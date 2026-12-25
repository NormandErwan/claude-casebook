# automate-changelogs: Set up a release-please style system for versions and changelogs
- **Status:** ready
- **Cost:** low
- **Gain:** medium
- **Context:** owner, 2026-12-25: wants a changelog system of the [release-please](https://github.com/googleapis/release-please) kind. Today each `CHANGELOG.md` is written by hand, a version bump edits `plugin.json` and every `SKILL.md` of the plugin, and the `tag` job of `.github/workflows/validate.yml` tags and releases the plugins listed in the marketplace (`CLAUDE.md` "Releasing"). release-please reads Conventional Commits and keeps a release PR open; merging it tags and publishes the release. Points that may not fit: its README highly recommends squash merges, while this repository's `main` also has merge commits; its notes come from commit messages, while `plugins/backlog/CHANGELOG.md` is written for the plugin's users; and only listed plugins are tagged here.
- **Next:** with `search-first`, compare release-please (one package per plugin, versions also bumped in the `SKILL.md` files), similar tools (changesets, git-cliff) and the present `tag` job, then give the owner the options and one recommendation.
- **Done when:**
  - [ ] the owner has chosen the tool and who writes the text of the notes (commit messages or a person)
  - [ ] a merged change to a plugin updates its `CHANGELOG.md`, its `plugin.json` and its `SKILL.md` versions without a hand edit, shown on one plugin
  - [ ] one system tags and releases: the `tag` job is replaced or kept, never both, and `CLAUDE.md` "Releasing" matches
