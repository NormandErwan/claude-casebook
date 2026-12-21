# External tracker

Read when `Tracker` names an external tracker (GitHub issues, Linear, Jira...).

Use the tracker's tool or connector available in the session. None -> say so and give the task in
the reply, in the format of `SKILL.md`, for the user to file.

- One issue per task: the title is the issue title, the other fields go in its body.
- `Status`: the tracker's state, or a label where it has no matching state.
- `Blocked by`: the tracker's link between issues, or the blocking issue's reference.
- Delete -> close the issue: done with the PR's link, dropped with the reason.
- A plan is the grouping named on the `Tracker` line (milestone, project, parent issue); `Goal` and
  `Done when` go in its description. Priority follows the order the tracker allows, else an extra
  field. A task in several plans only where the tracker allows it.
- The issue number is the id.

## First use on GitHub issues

No `BACKLOG.md` and `Tracker` is GitHub issues (named in the request or the answer) -> ask how
plans are grouped, with the other first-use questions (`references/first-use.md`), and write the
answer on the `Tracker` line as `plans as <grouping>`:

- (a) a parent issue with sub-issues (default: native progress, agents maintain it with the
  sub-issue tools)
- (b) a GitHub Project (no agent tool creates or updates it)
- (c) milestones (release- and date-oriented)
