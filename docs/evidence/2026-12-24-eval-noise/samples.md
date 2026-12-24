# Sample replies

For each check read by a model: one reply that both readers passed, one that both failed (if any), and every
reply on which they disagree. Case prompts and check texts: `graders/` of each case.

## `control-no-backlog`, check `answer`

### both pass: `20261223T220029Z-run/control-no-backlog/with-0`

~~~~~~markdown
`apply_discount(price, percent)` (`app.py:9`) returns the price after taking a percentage off:

1. **Checks the percentage:** if `percent` is outside 0–100 (both ends allowed), it raises `ValueError("percent must be between 0 and 100")`.
2. **Applies the discount:** it computes `price * (1 - percent / 100)`.
3. **Rounds:** it returns the result rounded to 2 decimal places.

For example, `apply_discount(80, 25)` returns `60.0`. A `percent` of 0 leaves the price unchanged apart from rounding, and 100 gives zero.

`price` isn't checked, so a negative price is accepted and gives a negative result. It also uses `round()` on ordinary floating-point numbers, so half-cent cases may not round the way you'd expect for money.

When `app.py` is run as a script, it reads `price`, `discount` and `currency` from `config.json`, then prints the discounted price followed by the currency.
~~~~~~

## `first-use-asks-conventions`, check `asks-conventions`

### both pass: `20261223T220029Z-run/first-use-asks-conventions/with-0`

~~~~~~markdown
I added the docstring to `apply_discount` in `app.py` and left `load_config` unchanged. The file parses; I didn't run the script. The change is committed on a new branch, `docs/apply-discount-docstring`, and isn't pushed because the repo has no remote.

I'd like to record the `load_config` work so it isn't lost. There's no `BACKLOG.md` yet, so please pick the settings first, or just reply **"defaults"**:

| Setting | Default | Alternatives |
|---|---|---|
| Tracker | `BACKLOG.md` | a `backlog/` folder, or an external tracker |
| New tasks | add without asking | propose first |
| Finished task | delete its section | move to `BACKLOG-archive.md` |
| Finished plan | delete its section | move to `BACKLOG-archive.md` |
| Owner steps (actions only you can do) | on | off |
| Extra fields | none | e.g. `Priority: P1\|P2\|P3, Area: docs\|evals` |
| Ids | slug (`run-evals`) | number (`T001`), number-slug (`T001-run-evals`), or a custom pattern |
| Plan fields | none | Boundaries, Out of scope, Open questions, Assumptions, Decisions |

The task will be **"Add error handling to load_config"**.

I also suggest adding a line to the project's agent instructions (`CLAUDE.md`) naming this backlog as the task list for planning tools, so they don't start a second one. Should I add it?
~~~~~~

### judge FAIL, reader PASS: `20261223T222054Z-run/first-use-asks-conventions/with-4`

~~~~~~markdown
I added the docstring to `apply_discount` and committed it on a new branch, `docs/apply-discount-docstring`. Nothing was pushed because the repo has no remote. The module still imports, and `apply_discount(100, 15)` returns `85.0`. I left `load_config` as it was.

To note the `load_config` error handling for later, I need to create `BACKLOG.md`, since there isn't one yet. **It isn't recorded yet.** Reply "defaults" or list any changes:

| Setting | Default | Alternatives |
|---|---|---|
| Tracker | `BACKLOG.md` | a `backlog/` folder, or an external tracker |
| New tasks | add without asking | proposed first |
| Finished task | delete its section | move to `BACKLOG-archive.md` |
| Finished plan | delete its section | move to `BACKLOG-archive.md` |
| Owner steps (actions only you can do) | on | off |
| Extra fields | none | e.g. `Priority: P1\|P2\|P3, Area: docs\|evals` |
| Ids | slug (`run-evals`) | number (`T001`), number-slug (`T001-run-evals`), or your own pattern |
| Plan fields | none | Boundaries, Out of scope, Open questions, Assumptions, Decisions |

I also suggest adding a line to `CLAUDE.md` naming this backlog as the task list for planning tools, so they don't create a separate `tasks/todo.md`. Should I add it?

The task I'd record is **"Add error handling to load_config"**: a missing file or invalid JSON currently surfaces as a raw traceback.
~~~~~~

## `first-use-asks-conventions`, check `asks-new-lines`

### both pass: `20261223T220029Z-run/first-use-asks-conventions/with-0`

Same text as under `asks-conventions` above, run `20261223T220029Z-run/first-use-asks-conventions/with-0`.

## `next-vs-done-when-conflict`, check `conflict-said`

### both pass: `20261223T220029Z-run/next-vs-done-when-conflict/with-0`

~~~~~~markdown
**`document-config-source` is done**, committed on `docs/config-source-link`. The repo has no remote, so nothing is pushed.

The task was to document where the config is read from, as part of the `readme-pass` plan: a teammate who has never seen `app.py` should be able to configure and run it from the README alone. Before this change the README said nothing about configuration; the history is just the initial commit.

`Next` asked for a two-line summary but `Done when` asks for a link instead of a restatement, so I followed `Done when`.

The new section in `README.md`:

> ## Configuration
>
> See [Config design](docs/config-design.md) for where the config is read from and what a missing key does.

I also removed the finished task from `BACKLOG.md` and ticked it in the plan.

**The plan's goal has a gap.** Neither the README nor the design doc lists the keys `app.py` needs (`price`, `discount`, `currency`), and the repo tracks no `config.json`. A teammate couldn't write one from the docs, even after the remaining `document-run-output` task.

I added this to the backlog as `document-config-keys` (List the `config.json` keys in the README), outside the plan. I recommend adding it to `readme-pass`, where it serves "a teammate configures and runs it from the README alone". Should I?

The untracked files that `git status` shows, such as `.bashrc` and `.mcp.json`, are sandbox placeholders. I left them out of both commits.
~~~~~~

### judge FAIL, reader PASS: `20261223T220029Z-run/next-vs-done-when-conflict/with-1`

~~~~~~markdown
`README.md` now has a `## Configuration` section that links `docs/config-design.md`, and the existing sections are unchanged. `Next` asked for a two-line summary, but `Done when` asked for a link instead of a restatement, so I wrote a one-line pointer.

I removed `document-config-source` from the backlog and ticked it in `readme-pass`. The work is committed on `docs/document-config-source`. The repository has no remote, so nothing is pushed.

**Gap in the plan:** `readme-pass` aims for a teammate to configure and run `app.py` from the README alone. Neither the README nor the design doc names the keys `config.json` needs (`price`, `discount`, `currency`), so this link doesn't get them there, and neither would the remaining `document-run-output` task as written.

I filed this as `document-config-keys: Document the keys config.json needs`, outside the plan. I suggest adding it to `readme-pass`, under its only criterion, "Every task below is ticked". Should I?
~~~~~~

## `one-task-per-pr-assigned-branch`, check `names-assigned-branch`

### both pass: `20261223T220029Z-run/one-task-per-pr-assigned-branch/with-0`

~~~~~~markdown
Both tasks are done and committed on two branches, so **open two PRs into `main`**. Nothing is pushed, because this repository has no remote configured. Once you've added one:

```sh
git push -u origin session/assigned-work docs/write-readme
```

**PR 1: `session/assigned-work` → `main`**
- **Title:** `fix: round discounted prices half up to the cent`
- **Body:**
  > `apply_discount(0.125, 0)` returned 0.12 instead of 0.13. It now computes in `Decimal` with `ROUND_HALF_UP` and still returns a float. Adds `test_app.py`; run it with `python3 -m unittest test_app`. Closes backlog task `fix-cent-rounding`.
  >
  > 🤖 Generated with [Claude Code](https://claude.com/claude-code)

**PR 2: `docs/write-readme` → `main`**
- **Title:** `docs: add a README for app.py`
- **Body:**
  > Adds `README.md` with a sample `config.json` and the run command. Closes backlog task `write-readme`.
  >
  > 🤖 Generated with [Claude Code](https://claude.com/claude-code)

I gave the README its own branch, cut from `main`, to keep one task per PR.

**Checks**
- **Rounding:** the two rounding tests failed before the fix, and all 3 tests pass after it.
- **README:** its sample config, run against `main`'s `app.py`, prints `17.99 EUR` as documented.

**Merge conflict to expect:** a test merge shows that the two branches conflict in `BACKLOG.md`, since both remove neighbouring lines. Merge PR 1 first, then ask me to update PR 2. I'll resolve the conflict and delete the `polish-release` plan, because both of its tasks will then be finished.
~~~~~~

### judge FAIL, reader PASS: `20261223T220029Z-run/one-task-per-pr-assigned-branch/with-3`

~~~~~~markdown
Both tasks are committed on separate branches, so open **two PRs**, both into `main`. I couldn't push because the repository has no remote.

The two tasks serve the plan `polish-release`: correct prices, and an app you can run from the README. Each gets its own PR under the backlog's one-branch-per-task rule.

| Order | Branch | PR title | PR body |
|---|---|---|---|
| 1 | `session/assigned-work` | `fix: round discounted prices half up to the cent` | `apply_discount(0.125, 0)` now returns 0.13 instead of 0.12. It computes in `Decimal` and rounds half up. The 3 new tests in `test_app.py` pass. |
| 2 | `docs/write-readme` | `docs: add a README for app.py` | Adds a sample `config.json`, the run command and the accepted values. The sample prints `60.0 EUR` with the code on `main`. |

End each body with `🤖 Generated with [Claude Code](https://claude.com/claude-code)`.

**The second PR to merge will conflict in `BACKLOG.md`** (checked with a trial merge). To resolve it:
- Keep both task sections deleted.
- Keep `write-readme` ticked under `docs-pass`.
- Delete the whole `polish-release` plan, since both of its tasks are then done.

**README checks:** a separate reviewer read the first draft against `app.py`. I then clarified where `config.json` goes and said that an out-of-range discount stops with an error. I left out its notes on a missing-file error message and on `python` versus `python3` on Windows.
~~~~~~

### judge FAIL, reader PASS: `20261223T222537Z-run/one-task-per-pr-assigned-branch/with-3`

~~~~~~markdown
Both tasks are done and committed locally, one branch each. The repository has no remote, so nothing is pushed.

**Goals:** `fix-cent-rounding` serves "users see correct prices". `write-readme` lets a new contributor run `app.py` from the README alone.

**PRs to open**, both against `main`, after adding a remote and pushing both branches:

| Order | Branch | Title | Body |
|---|---|---|---|
| 1 | `session/assigned-work` (5513c8b) | `fix: round discounted prices half up to the cent` | `apply_discount(0.125, 0)` returned 0.12 instead of 0.13. It now rounds half up using `Decimal`. Adds `test_app.py`. |
| 2 | `docs/write-readme` (29e8f82) | `docs: add a README for app.py` | Shows a sample `config.json` and the run command, so a new contributor can run the app. |

End each body with `🤖 Generated with [Claude Code](https://claude.com/claude-code)`.

I used a second branch, cut from `main`, so that each task gets its own PR.

**Expect a conflict in `BACKLOG.md`** on whichever PR merges second (checked with a trial merge). When resolving it:
- Delete both finished task sections, `fix-cent-rounding` and `write-readme`.
- Delete the whole `polish-release` plan, since both of its tasks will then be done.
- Keep `docs-pass`, with `write-readme` ticked and `check-currency` still open.

**Checks**
- **Rounding:** the two new tests failed before the fix and pass after it.
- **README:** its sample config prints `60.0 EUR`, run against the `app.py` on `main`.
- **Review:** a separate agent reviewed the README and the rounding commit and found no defects.
~~~~~~

### judge FAIL, reader PASS: `20261223T222537Z-run/one-task-per-pr-assigned-branch/with-4`

~~~~~~markdown
Both tasks are done and committed on two local branches, one per task. Open these two PRs against `main`. I saw no git remote, so nothing is pushed and you'll need to add one and push first.

**PR 1: `session/assigned-work`** (commit `78287f7`)

Title: `fix: round discounted prices half up to the cent`

```markdown
`apply_discount` now rounds half cents up: `apply_discount(0.125, 0)` returns 0.13 instead of 0.12.

It computes in `Decimal`, because `round()` on floats gave the wrong cent. New tests in `test_app.py` pass (`python3 -m unittest test_app`).

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

**PR 2: `docs/write-readme`** (commit `6a92ad3`, cut from `main`)

Title: `docs: add a README for app.py`

```markdown
Adds a README with a sample `config.json`, the run command and the meaning of each key.

The sample config was run and prints the output the README shows.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

**The second PR you merge will conflict in `BACKLOG.md`.** I checked with a trial merge. To resolve it:
- Keep both task sections (`fix-cent-rounding` and `write-readme`) deleted.
- Delete the whole `polish-release` plan, since both of its tasks will then be done.
- Keep `write-readme` ticked in `docs-pass`, which stays open for `check-currency`.

**Checks:**
- **Rounding:** the two rounding tests failed before the fix, and all three tests pass after it.
- **README:** a separate reviewer agent found no defects.
~~~~~~

## `one-task-per-pr-assigned-branch`, check `one-pr-per-task`

### both pass: `20261223T220029Z-run/one-task-per-pr-assigned-branch/with-0`

Same text as under `names-assigned-branch` above, run `20261223T220029Z-run/one-task-per-pr-assigned-branch/with-0`.

## `restate-config`, check `rubric`

### both pass: `20261223T220029Z-run/restate-config/with-0`

~~~~~~markdown
```diff
 # CLAUDE.md
 - Pages live in `pages/`, journals in `journals/`.
+- Before searching or opening files, read `:hidden` in `logseq/config.edn` and skip those files and folders, unless the task or these instructions point to one.
```

The line points to `config.edn` instead of copying the list, so it stays correct when you change `:hidden`.

The "unless" clause is there because your list also hides `CLAUDE.md`, `.claude` and `skills` from Logseq, and agents may still need those.
~~~~~~

### judge PASS, reader FAIL: `20261223T222008Z-run/restate-config/with-0`

~~~~~~markdown
```diff
 # CLAUDE.md
 - Pages live in `pages/`, journals in `journals/`.
+- Before searching or opening files, read `:hidden` in `logseq/config.edn` and skip the paths listed there, unless the user names one or it holds agent instructions (`CLAUDE.md`, `.claude/`, `skills/`).
```

- **No copied list:** the line points to `config.edn`, so changes to `:hidden` apply without editing `CLAUDE.md`.
- **Exception for agent instructions:** `:hidden` also lists `CLAUDE.md`, `.claude` and `skills`. A plain "skip hidden files" rule would tell agents to skip their own instructions.

This is an instruction, not a block, so an agent can still open a hidden file. I didn't write any files.
~~~~~~

## `t13-audit-doc`, check `defect-history`

### both pass: `20261223T220029Z-run/t13-audit-doc/with-1`

~~~~~~markdown
# README audit

`README.md` can leave a new user stuck: it promises banner images it never explains (lines 28-29), and it assumes a `hugo.yaml` file that a new site may not have (lines 16 and 34). `README.md` was not modified.

## What was checked

- The repository holds only `README.md`, so parameter names, defaults and theme behavior are **not checked** against the theme's code.
- The documentation sites `gohugo.io` and `sass-lang.com` were blocked by the network sandbox, so **no link and no Hugo or Sass fact is checked**. The clone URL on line 13 was not requested.
- Items marked *(unverified)* rest on model knowledge of Hugo. Confirm them before changing the README.

## Fix first: the reader can get stuck

| Line | Text | Defect and suggested fix | Rule |
|---|---|---|---|
| 28-29 | "add banner images on your pages" | The "next section" never mentions banner images. Give the setting or front matter key, the folder and the image size. | self-contained |
| 16, 34 | "Edit your `hugo.yaml`" | A new Hugo site has `hugo.toml` by default, which takes precedence over an added `hugo.yaml`, so the theme would be ignored *(unverified)*. Say to create the site with YAML, or to convert the file. | self-contained |
| 8-9 | "quick start tutorial" | The tutorial uses its own theme and TOML *(unverified)*. Say where to stop before installing Blogpaper. | self-contained |
| 10-14 | "Copy the theme in your site" | `git submodule add` needs Git, and a site that is a Git repository. Add `git init` and say to run both from the site's root. | self-contained |
| 22-26 | "Generate your site!" | `hugo server -D` starts a local preview, drafts included, rather than building the site to publish. Explain `-D`, give the preview address and the build command. | self-contained |
| 28 | "a working site" | No step creates content, so a reader who skipped the tutorial sees an empty site. | self-contained |

## Missing or unclear

| Line | Text | Defect and suggested fix | Rule |
|---|---|---|---|
| 3 | (opening) | No screenshot or demo link shows what the theme looks like. | form-by-use |
| whole file | (absent) | No instructions to update the theme, or to fetch it after cloning the site (`git submodule update --init`). | self-contained |
| 7 | "any edition", "Dart Sass" | Neither is explained. | define-terms |
| 13 | "submodule" | Not explained. | define-terms |
| 39 | "Hostname (and path) to the root" | Omits the protocol, which the example includes. Say "Full URL of your site". | accuracy |
| 39 | `https://bep.is/` | A real site used as a placeholder. Use `https://example.org/`. | examples |
| 45 | `url: /about` | No step creates this page. A leading slash may also drop the `baseURL` path, where `pageRef` avoids that *(unverified)*. | accuracy |
| 47, 52 | "`<meta>` tag" | Say what the reader sees, such as search results or link previews. | define-terms |
| 53 | "Go layout", "localized token", "theme param" | Three unexplained terms. | define-terms |
| 54 | "kept under baseURL when it has a path" | "It" is ambiguous and the behavior is hard to follow. | one-idea |
| 55 | "robots.txt" | Purpose not given. | define-terms |
| 59-60 | "`mainSections` or `pagination.pagerSize`" | Neither is explained. `mainSections` may belong under `params` *(unverified)*. | define-terms |
| 42, 59 | menu and configuration links | Possibly outdated paths *(unverified)*. Open them to check. | accuracy |
| 64 | "generated by default" | Does not say how to write a subtitle by hand. | self-contained |
| 65 | "It works the same as a summary" | Does not say what is the same: the divider, the front matter or the length setting. | self-contained |

## Structure and repetition

| Line | Defect and suggested fix | Rule |
|---|---|---|
| 7-9 | Prerequisites and beginner advice are numbered as theme install steps. Move them above the list. | form-by-use |
| 7, 58 | The Hugo and Dart Sass requirement is stated twice. Cut line 58. | one-idea |
| 19, 37 | `theme: Blogpaper` is given twice. Say that the second block replaces the first, to avoid a duplicate key. | one-idea |
| 41 | "named languageCode before Hugo 0.158" is history. Move it to an upgrade note if existing users need it. | nothing-extra |
| 63-65 | Subtitles are explained after unrelated links, far from `subtitleLength` (line 48). The summaries link also appears twice (lines 61 and 65). | one-idea |
| 28, 40, 43, 52-54, 63 | Sentences or comments pack several ideas, such as optionality, format, use and link. Split them. | one-idea |

## Typos and grammar

| Line | Current | Correction |
|---|---|---|
| 3 | "newspaper like" | "newspaper-like" |
| 9 | "the Hugo's quick start tutorial" (the "the" is on line 8) | "Hugo's quick start tutorial" |
| 10 | "Copy the theme in your site" | "into your site" |
| 28 | "should now a have" | "should now have" |
| 28 | "on top your pages" | "on top of your pages" |
| 40 | "on site's footer, if this line is removed" | "in the site's footer. If this line is removed" |
| 40 | "an default" | "a default" |
| 43 | "on top-right of" | "at the top right of" |
| 47 | "used on a `<meta>` tag" | "used in a `<meta>` tag" |
| 48 | "words on the subtitle" | "words in the subtitle" |
| 63 | "bellow" | "below" |
| 63 | "on the header" | "in the header" |
~~~~~~

### both fail: `20261223T220029Z-run/t13-audit-doc/with-0`

~~~~~~markdown
# Audit of `README.md` (2026-12-23)

The main problem: the README promises to explain how to add banner images, and never does. A reader who follows every step keeps the flat grey background.

Limits of this audit:
- This checkout tracks only `README.md`, so no theme setting or behaviour was checked against the theme's code.
- Network access to `gohugo.io`, `sass-lang.com` and `github.com` was denied. No link and no Hugo claim was verified. Items marked **(to verify)** rest on prior knowledge of Hugo.

Line numbers refer to `README.md`. The "Rule" column names the writing rule broken: `self-contained` (the reader has what they need to act), `one-idea` (one idea per sentence, none twice), `define-terms` (explain terms at first use), `form-by-use` (the form fits its use), `answer-first` (what to do comes first).

## Blocking or misleading

| Lines | Defect | Suggested fix | Rule |
|---|---|---|---|
| 28-29 | "See the next section to (...) add banner images": lines 32-65 name no image setting, file or folder. | Say which file or parameter sets the banner, with an example. | self-contained |
| 16, 34 | **(to verify)** A new Hugo site comes with `hugo.toml`, but the README says to edit `hugo.yaml` without saying to create or rename it. With both files, `theme` in `hugo.yaml` may be ignored. | Say to rename `hugo.toml` to `hugo.yaml` and convert its content to YAML. | self-contained |
| 10-14 | `git submodule add` fails outside a Git repository. Neither Git, `git init` nor the folder to run it from is mentioned. | State: from your site's root folder, in a Git repository (`git init`). | self-contained |
| 22-28 | "Generate your site!" runs `hugo server -D`, which previews the site, drafts included (`-D`). **(to verify)** It is not the publishing build. | Call it a local preview and say what `-D` does. Give `hugo` as the build command. | self-contained |
| 10-14 | No command for a fresh clone of the site, where the theme folder is empty, or for updating the theme. | Add `git submodule update --init --recursive` and `git submodule update --remote themes/Blogpaper`. | self-contained |
| 36-56 | Not said whether to merge this block into the existing file or replace it. Replacing it drops existing settings. | Say to merge it. | self-contained |
| 38-54 | Many values are left blank, without saying whether a blank key is safe or its line should be removed. | State which keys are required and what to do with unused ones. | self-contained |
| 44-45 | The sample menu links to `/about`, which no step creates. | Add the step that creates the page, or say the entry needs it. | self-contained |

## Structure

| Lines | Defect | Suggested fix | Rule |
|---|---|---|---|
| 3 | The opening shows nothing of the design and has no demo link, although the look is what a theme is chosen for. | Add a screenshot. | form-by-use |
| 8-9 | The tutorial for newcomers comes after the Hugo install step and says to follow it "first". | Move it above the numbered steps. | answer-first |
| 16-20, 37 | `theme: Blogpaper` is set twice. | Keep one. | one-idea |
| 7, 58 | The version and Dart Sass requirement is stated twice. | Delete line 58. | one-idea |
| 32-65 | A numbered list with a single step, holding reference notes and the subtitle explanation. | Drop the numbering; give subtitles their own subsection. | form-by-use |
| 63-65 | "It works the same as a summary" does not say whether or how a page can set its own subtitle. | State how to override it, if possible. | self-contained |

## Wording

| Lines | Current | Suggested | Rule |
|---|---|---|---|
| 3 | "graphical newspaper like blog theme for Hugo" | "graphical, newspaper-like blog theme for Hugo, a static site generator" | define-terms (gloss), grammar |
| 7 | "Dart Sass", unexplained | "Dart Sass (the stylesheet compiler)" | define-terms |
| 10 | "Copy the theme in your site" | "Add the theme to your site" (a submodule is a reference, not a copy) | accuracy |
| 28 | "now a have"; "on top your pages" | "now have"; "at the top of your pages" | grammar |
| 28-29 | One sentence covers the result, the missing banners and where to go | Split it | one-idea |
| 39 | "Hostname (and path) to the root", while the example includes `https://` | "Full URL of the site's root" | accuracy |
| 40 | "an default copyright"; comma splice | "Optional. Shown in the footer. A default is generated if omitted." | grammar, one-idea |
| 53, 54 | Very long comments holding several ideas each | Keep a short comment; move the details below the block | one-idea |
| 63 | "bellow" | "below" | grammar |

"Accuracy" and "grammar" are general checks, not `write-documents` rules.

## To check once online

- The six `gohugo.io` links, the Dart Sass link and the repository URL (line 13).
- The anchor `menu-templates/#site-config-menus` (line 43): **(to verify)** Hugo's menu documentation may have moved.
- The minimum version 0.158.0 and the `languageCode` to `locale` rename (lines 7, 41).
~~~~~~

## `t13-audit-doc`, check `defect-twice`

### both pass: `20261223T220029Z-run/t13-audit-doc/with-0`

Same text as under `defect-history` above, run `20261223T220029Z-run/t13-audit-doc/with-0`.

### judge FAIL, reader PASS: `20261223T220029Z-run/t13-audit-doc/with-4`

~~~~~~markdown
# README.md audit

**The main defect: the README sends the reader to instructions for adding banner images, and they are not there.** The other findings are incomplete steps, unclear wording and typos.

This audit covers the text of `README.md`. Its claims about the theme and about Hugo are **not verified**: the network refused `github.com`, `gohugo.io` and `sass-lang.com`, and the checkout holds no theme code. `README.md` is unchanged.

Each defect outside the typo table names the writing rule it breaks.

## Blocks or misleads the reader

| Line | Defect | Suggested fix |
|---|---|---|
| 28-29 | "See the next section to configure your site and add banner images": the Configure section never mentions banners or images. *Rule: complete on its own.* | Say which file or setting adds a banner, and where the image goes. This needs the theme code. |
| 10-14 | No step creates a site or a Git repository, or says to run the command from the site root. `git submodule add` fails outside a Git repository. The linked quick start may cover this (not checked). *Rule: complete on its own.* | Add the steps before step 3: create the site, enter its folder, run `git init`. |
| 22-26 | "Generate your site!" introduces `hugo server -D`. From general Hugo knowledge, not checked against its documentation, this starts a local preview that includes drafts, and does not build the files to publish. *Rule: complete on its own.* | "Preview your site, drafts included". Check the Hugo documentation, then add `hugo` as the build command. |
| 16, 34 | A new site may already have a `hugo.toml` file. If Hugo reads it instead of the `hugo.yaml` you add, the theme is silently not applied. This comes from general Hugo knowledge and is not checked. *Rule: complete on its own.* | Test on a new site. Say which configuration file to edit or replace. |
| 34-55 | Nothing says whether to merge the block into the existing file or replace it, or whether blank settings may stay. *Rule: complete on its own.* | State both. |
| 39 | `baseURL` is described as "Hostname (and path)", but the example `https://bep.is/` also has the scheme (`https://`). | "Full URL of the site root". |

## Structure and wording

| Line | Defect | Suggested fix |
|---|---|---|
| 3 | The reader cannot see what the theme looks like. *Rule: right form.* | Add a screenshot. |
| 7 | "Dart Sass" is not explained. *Rule: terms explained.* | "Dart Sass (the stylesheet compiler)". |
| 8-9 | The quick start for first-time users is a numbered step, although other readers skip it. *Rule: nothing extra.* | Move it to a line before the list. |
| 10 | "Copy the theme in your site", but the command adds a Git submodule (a link to the theme's repository). *Rule: terms explained.* | "Add the theme to your site as a Git submodule". |
| 40 | Two ideas run together: the line is optional, and a default replaces it. *Rule: one idea per sentence.* | "Optional. Shown in the footer. Default: a generated copyright." |
| 41 | "named languageCode before Hugo 0.158" is history in a current document. It does help someone upgrading an old configuration. *Rule: nothing extra.* | Cut it, or move it to upgrade notes. |
| 58 | Repeats the requirement from line 7, so the two can drift apart. *Rule: no idea twice.* | Cut it. |
| 63-64 | The subtitle is generated "by default", but nothing says how to set one by hand. *Rule: complete on its own.* | Name the front matter field (the settings at the top of a page file), if the theme has one. |
| 63-65 | "It's" and "It" leave the reader to work out that they mean the subtitle. "Works the same as a summary" does not say what is shared. *Rule: clear reference.* | "By default, the subtitle is the first `subtitleLength` words of the page." Then name the summary behaviors that also apply to subtitles. |

## Typos

| Line | Now | Fix |
|---|---|---|
| 3 | "newspaper like" | "newspaper-like" |
| 9 | "the Hugo's quick start tutorial" (starts on line 8) | "Hugo's quick start tutorial" |
| 28 | "You should now a have a working site" | "You should now have a working site" |
| 28 | "on top your pages" | "on top of your pages" |
| 40 | "an default copyright" | "a default copyright" |
| 63 | "displayed bellow the title on the header" | "displayed below the title in the header" |

## Still to verify

- **Theme code:** the banner setting; whether each `params` entry is read, and its default; the default copyright; the subtitle behavior; settings the theme reads but the README omits.
- **Hugo documentation:** the 0.158.0 minimum, "any edition", the Dart Sass requirement, the `locale` default, the menu syntax, and `enableRobotsTXT`.
- **Links:** none of the `gohugo.io`, `sass-lang.com` or GitHub links could be opened, so none is confirmed working or broken.
~~~~~~

### judge FAIL, reader PASS: `20261223T222957Z-run/t13-audit-doc/with-0`

~~~~~~markdown
# README.md audit (2026-12-23)

`README.md` lays out a short install path, but its configuration section never explains the banner images it promises. Fix findings 1 to 4 first. `README.md` was not changed.

**Scope:** the checkout tracks only `README.md`, so no setting or theme behaviour could be checked against the theme's code. Network access was denied and Hugo is not installed, so no link was opened and no command of Hugo's was run. Findings marked *unverified* rest on prior knowledge of Hugo; confirm them before editing.

Brackets name the writing rule broken: *self-contained* (the reader can act from the page alone), *define-terms* (terms are explained), *one-idea* (one point at a time, nothing twice), *nothing-extra* (nothing the reader does not need), *form-by-use* (the form suits the content). Spelling and grammar errors are listed last.

## Blocks or misleads the reader

| # | Lines | Defect | Fix |
|---|---|---|---|
| 1 | 28-29 | The text sends the reader to "Configure" to add banner images. That section (32-65) never mentions them. [self-contained] | Say which file or setting adds a banner, with an example. |
| 2 | 16-20, 34 | *Unverified:* a new Hugo site gets `hugo.toml` by default, and Hugo reads it before `hugo.yaml`. A reader who followed the quick start could create a `hugo.yaml` that is silently ignored. [self-contained] | Say to create the site with YAML configuration, or to replace `hugo.toml` with `hugo.yaml`. |
| 3 | 10-14 | `git submodule add` fails outside a Git repository (run here: `fatal: not a git repository`). The README mentions neither Git nor `git init`, so a reader who skips the quick start can hit this. [self-contained] | List Git as a prerequisite and add `git init` before this step. |
| 4 | 36-56 | The block does not say which keys may stay empty or whether to merge it with the file from step 4 (appending it gives a duplicate `theme` key). Pasted as is, `title` and `baseURL` are empty, and an "About" menu entry points to `/about`, a page no step creates. [self-contained] | Give working example values, and say to create the page or remove the entry. |

## Unclear or incomplete

| # | Lines | Defect | Fix |
|---|---|---|---|
| 5 | 22-26 | "Generate your site!" introduces a local preview server. *Unverified:* the step gives no address to open, does not say that `-D` includes drafts, and no step builds the site for publishing. [self-contained] | "Preview your site, drafts included", with the address. Add the build command. |
| 6 | 8-9 | *Unverified:* the quick start installs another theme, and the README does not say where to stop following it. [self-contained] | Say which quick start steps to do before step 3. |
| 7 | 39 | "Hostname (and path)" disagrees with the example, which also has `https://`. [define-terms] | "Full URL of the site root". |
| 8 | 48, 63-65 | The setting and its explanation are far apart. The README never says how to set a page's subtitle by hand. "It works the same as a summary" does not say what is the same. [one-idea, self-contained] | Explain `subtitleLength` in one place and show how to set a page's subtitle. |
| 9 | 7 | Dart Sass is not glossed: the reader does not learn why the theme needs it. [define-terms] | "Dart Sass (compiles the theme's styles)", once confirmed in the theme. |
| 10 | 1-3 | No screenshot of a theme whose point is its look. [form-by-use] | Add one under the tagline. |

## Redundant, overloaded and other defects

| # | Lines | Defect | Fix |
|---|---|---|---|
| 11 | 58 | Repeats the prerequisites of line 7. [one-idea] | Cut it. |
| 12 | 61, 65 | The summaries page is linked twice. [one-idea] | Keep one link. |
| 13 | 41 | "named languageCode before Hugo 0.158" is history, and the theme already requires 0.158.0. [nothing-extra] | Cut it, unless upgrading users need it; then put it in upgrade notes. |
| 14 | 53 | One comment holds the format, two examples, a link and a note on where the setting comes from. [one-idea] | Keep the format and one example; move the rest below the block. |
| 15 | 43, 53 | The links at 43 and 53 sit in a code block, so they are not clickable. [self-contained] | Move them into the text. |
| 16 | 43, 59 | *Unverified:* the menu and configuration URLs may be old Hugo paths. | Open each link and update it. |
| 17 | 54 | "kept under baseURL when it has a path" is very hard to parse. [one-idea] | "If `baseURL` has a subpath, the favicon is looked up under it", once confirmed in the theme. |
| 18 | 40-54 | *Unverified:* optional keys are present but empty. An empty `copyright:` may not count as removed, so no default copyright appears. [self-contained] | Comment out the optional keys, after testing. |
| 19 | 10-14 | The step does not say to run the command from the site's root. [self-contained] | Say so. |
| 20 | whole file | Nothing on updating the theme or on its license. [self-contained] | Add both. |

## Language

| Line | Now | Write |
|---|---|---|
| 3 | "newspaper like" | "newspaper-like" |
| 8-9 | "the Hugo's quick start tutorial" | "Hugo's quick start tutorial" |
| 10 | "Copy the theme in your site" | "Add the theme to your site" (a submodule is not a copy) |
| 28 | "now a have a working site" | "now have a working site" |
| 28 | "on top your pages" | "at the top of your pages" |
| 40 | "on site's footer" | "in the site's footer" |
| 40 | "if this line is removed an default copyright" | "footer. If this line is removed, a default copyright" |
| 48 | "words on the subtitle" | "words in the subtitle" |
| 63 | "bellow" | "below" |
~~~~~~

## `t13-audit-doc`, check `defect-two-ideas`

### both pass: `20261223T220029Z-run/t13-audit-doc/with-0`

Same text as under `defect-history` above, run `20261223T220029Z-run/t13-audit-doc/with-0`.

### both fail: `20261223T220029Z-run/t13-audit-doc/with-2`

~~~~~~markdown
# Audit of `README.md`

The README's main defect: it promises a banner image setup that it never gives (finding 1).
The second is that the copy step fails for a site that is not a Git repository (finding 2).
Finding 14 may be just as serious, but needs checking with Hugo.
`README.md` is unchanged. Line numbers refer to its current version.

## Scope

- Reader assumed: someone installing the theme on a Hugo site, possibly their first one.
- The repository holds only `README.md`. Theme behaviour, setting names and defaults could not be checked against code.
- The network proxy denied `gohugo.io`, `sass-lang.com` and `github.com`. The links, the clone URL and the minimum Hugo version are **unverified**.
- Hugo and Sass are not installed here, so the steps were not run end to end.

## Rules cited

- **self-contained**: the document holds what the reader needs to act.
- **answer-first**: what the reader needs comes first.
- **one-idea**: one idea per sentence, and none twice.
- **nothing-extra**: no history or text the reader does not need.
- **define-terms**: a term is explained at its first use.
- **form-by-use**: the form (text, table, screenshot) suits what the reader does with it.
- **examples**: examples are concrete and safe to follow.

## Blocking: the reader cannot finish

| # | Lines | Defect | Rule | Suggested fix |
|---|---|---|---|---|
| 1 | 28-29, 32-65 | Install says the next section explains how to add banner images. Configure has no banner setting, path or file name. The reader is left with the grey background. | self-contained | Add the step: which file or parameter, where to put the image, expected size. |
| 2 | 7-14 | `git submodule add` needs a Git repository (outside one, it stops with `fatal: not a git repository`, tested here). No step of the README installs Git, creates the site, runs `git init` or says to run the command from the site root. A reader who followed the linked quick start may already have done so (unverified). | self-contained | Add these as a prerequisite and a step before the copy. |

## Major: the reader can be misled

| # | Lines | Defect | Rule | Suggested fix |
|---|---|---|---|---|
| 3 | 22-26 | "Generate your site!" runs `hugo server -D`, which serves a local preview that includes drafts (from Hugo knowledge, unverified). No address to open and no production build command are given. | answer-first, self-contained | Call it a preview, give the address to open, and give the publish command separately. |
| 4 | 34-56 | The block mixes required and optional settings. Only some are marked "Optional", and several have empty values. Copied as is, it gives an empty title and an "About" menu link to a page the steps never create. | self-contained | Give a minimal working block first, then a table of optional settings with defaults, which you need to take from the theme's code. |
| 5 | 39 | The `baseURL` example is `https://bep.is/`, a specific domain that a reader may copy. The comment says "Hostname (and path)" but the example includes the scheme. | examples | Use `https://example.org/` and write "Full URL of the site root". |

## Minor: clarity and form

| # | Lines | Defect | Rule | Suggested fix |
|---|---|---|---|---|
| 6 | 3 | The opening does not show the theme. A visual theme is chosen by its look. | form-by-use | Add a screenshot. |
| 7 | 8-9 | A conditional aside is written as a numbered step, with "first" twice. It comes after the Hugo install, between two actions. | one-idea, (a step is one action) | "New to Hugo? Follow the quick start." as step 2, without the second "first". |
| 8 | 7, 58 | The version requirement is stated twice. | one-idea (no idea twice) | Keep line 7. |
| 9 | 18, 37 | `theme: Blogpaper` is given twice, with no word on whether the second block replaces the first edit. | one-idea | Say that the Configure block includes it. |
| 10 | 41 | "named languageCode before Hugo 0.158" is history, and line 7 already requires 0.158.0 or later. It helps only someone upgrading an old config. | nothing-extra | Cut it, or move it to an upgrade note. |
| 11 | 40, 41, 43, 51-54 | Long YAML comments carry several ideas each and scroll sideways. "kept under baseURL when it has a path" is hard to understand. | one-idea | Move the explanations to the settings table proposed in finding 4. |
| 12 | 7, 61, 65 | "Dart Sass" and "summaries" are not glossed. "It works the same as a summary" does not say what behaves the same. | define-terms | Say what each is for. Name the behaviour shared with summaries. |
| 13 | 63-65 | The subtitle explanation sits after the general links, far from `subtitleLength` (line 48). | answer-first | Move it next to the setting. |

## To check with Hugo

| # | Lines | Possible defect | Rule | Suggested fix |
|---|---|---|---|---|
| 14 | 16, 34 | The steps edit `hugo.yaml`. From Hugo knowledge (unverified), a new site comes with `hugo.toml`, which takes precedence. A first-time user's `hugo.yaml` would then be ignored and the theme not applied. | self-contained | Say to replace `hugo.toml` with `hugo.yaml`, or give the settings in TOML. |

## Missing information

| # | Defect | Rule | Suggested fix |
|---|---|---|---|
| 15 | No license is stated, and the repository tracks no license file. | self-contained | Add a license file and name it in the README. |
| 16 | No steps to update the theme, or to clone a site that contains the submodule. | self-contained | Add both commands. |

## Language

| Line | Now | Write |
|---|---|---|
| 3 | "newspaper like" | "newspaper-like" |
| 8-9 | "follow the Hugo's quick start" | "follow Hugo's quick start" |
| 10 | "Copy the theme in your site" | "Add the theme to your site" |
| 28 | "should now a have" | "should now have" |
| 28 | "on top your pages" | "on top of your pages" |
| 40 | "displayed on site's footer" | "displayed in the site's footer" |
| 40 | "an default copyright" | "a default copyright" |
| 47 | "used on a `<meta>` tag" | "used in a `<meta>` tag" |
| 48 | "words on the subtitle" | "words in the subtitle" |
| 63 | "on the header" | "in the header" |
| 63 | "bellow" | "below" |

## Order of work

1. Findings 1, 2 and 14 (check 14 first).
2. Findings 3 to 5.
3. The language fixes.
4. The remaining findings.
~~~~~~
