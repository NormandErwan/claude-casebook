# Folder mode

Read when `Tracker` is `backlog/`. Applies the rest of `SKILL.md` unchanged, with these differences.

`Tracker: backlog/`:

```
BACKLOG.md               header, ## Conventions, optional ## Order
backlog/
  plans/<id>.md          one plan
  tasks/<id>.md          one task
  archive/plans/, tasks/ finished ones, when Conventions say move to archive
```

- A file starts with `# <id>: <Title>`, then the fields of `Format` or `Plans`, unchanged. The file
  name is the id. There is no `## Plans` or `## Tasks` heading.
- Wherever this skill says section, read file. Delete a task or a plan -> delete its file. Task
  finished -> tick it in each plan file that lists it.
- `## Order` lists the ids to rank first (plans, then unplanned tasks), one per line, in rank
  order; an id not in it ranks after them, in id order. Delete a file -> drop its id from the list.
- Move the tasks and plans between `BACKLOG.md` and `backlog/` only when the user asks, in one
  commit, ids kept, `Tracker` changed.
