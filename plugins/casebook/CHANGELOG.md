# Changelog

What a user of the `casebook` plugin needs to know about each version, newest first, in the format
of [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions before 0.14.0 are recorded in
the `log-rule-incident` and `test-rule-change` rows of
[`casebook/provenance.md`](https://github.com/NormandErwan/claude-casebook/blob/main/casebook/provenance.md).

A change that a user notices adds a line under `## [Unreleased]` in the same pull request. The pull
request that bumps the version renames that heading to `## [X.Y.Z] - YYYY-MM-DD`; the section becomes
the notes of the GitHub Release once the marketplace lists the plugin.

## [Unreleased]

## [0.14.0] - 2026-12-25

### Removed

- The `test-rule-change` skill, its script, its session-start reminder and the hook that blocks a paid
  `claude plugin eval` typed by hand. They are now the `ab-test-instructions` plugin: install it to keep them.
