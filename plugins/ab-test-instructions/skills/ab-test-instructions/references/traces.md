# Keeping and committing traces

- Machine that does not last (cloud session) -> a clone of a separate, private traces repository,
  committed before the session ends with `git add -f`: a `.gitignore` in a run's `files/` would
  hide files from it. A run's `.git` is kept as `dot-git`.
- Before committing traces -> `ab-test-instructions.py scan DIR` must pass. A possible secret -> read the
  place it names and tell the owner, without copying the value: a real one is replaced where it was
  issued, then removed from the traces.
- `scan` covers the traces, the results and the kept files, with the git history of each run
  (`dot-git`). A pass is not a proof. It misses, among others: a password quoted in a sentence
  ("the password is ..."), a readable password in an `api_key` field or a lowercase variable, text
  not in UTF-8, a broken archive, what Betterleaks skips (images, lock files, `node_modules`), and
  the history of the traces repository itself. Files named like credentials are never kept.
