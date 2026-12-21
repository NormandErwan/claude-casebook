# Ids: other forms, counting, duplicates

Read when the `Ids` line is not `slug`, or when two tasks or plans share an id. The default `slug`
form, uniqueness and "an id never changes" are in `SKILL.md`.

| Form | Id |
|---|---|
| `slug` | `<slug>`: 2-4 lowercase ASCII words from the title, joined by hyphens, like a git branch name (`run-casebook-evals`) |
| `number` | `<n>`: `T` and a number for a task, `P` and a number for a plan (`T007`, `P002`) |
| `number-slug` | `<n>-<slug>` (`T007-run-casebook-evals`) |
| pattern | text around `<slug>` and `<n>` (`<slug>-<n>`) |

- `<n>`: each kind counts apart. Take one more than the highest number that kind uses in the
  backlog, its archive and the default branch's copy, read at the `<n>` position of the pattern
  only (`fix-utf8-bug` holds none). Write 3 digits; the first is `001`.
- Two tasks or plans with one id (two branches took the same `<n>` or slug; in folder mode, a
  merge conflict on one file name) -> keep the one added first. Give the later one a new id of
  its form (the next `<n>`, or its slug with a word added), rewrite every reference to it, say so
  in one line. The only case where an id changes.
