---
name: log-rule-incident
version: 0.11.1
description: Use when the user corrects you, when a rule or skill failed to fire or did not cover
  the case, when a tool block forced another approach, or when the user states a new preference.
  Also when adding, rewording or retiring a rule in a CLAUDE.md or a skill, or when asked to
  process pending retrospective entries.
---

# Log Rule Incident

## Overview

A rule earns its place with a logged case. Two ledgers at the repo root keep the cases:

| Ledger | One row per | Written |
|---|---|---|
| `casebook/retrospective.md` | incident: a correction, a rule that did not fire, a forced workaround | at once, as one more row |
| `casebook/provenance.md` | rule: why it exists, what changed it | in the commit after the rule changes |

Missing ledger -> copy it from `templates/` in this skill's directory first.

## Filing an incident

Add one row at the end of the ledger:

```
| <date> | <events> | <class> | <evidence> | <smallest change> | <rule it replaces, or nothing> | proposed | - |
```

- `events`: one or more of `fact-corrected`, `skill-gap`, `tool-blocked`, `new-preference`.
- `class`: the kind of failure, never this instance. Test: would the row still read true
  on a different task, file and wording? If not, it names the instance.
- `evidence`: what lets a later session, which has none of this context, check the row: the
  user's words quoted as `user: "..."`, a commit, PR or `file:line`, a command and its output.
  Your own reading of what went wrong is marked `hypothesis:`, never stated as fact. Nothing
  to cite -> `none`.
- `smallest change`: extend an existing rule before proposing a new one. A skill's own
  misbehavior goes back to that skill.

Then reply with one line: how many rows, and their event classes. Do not change the rule now:
the row is `proposed` until someone processes it.

## Recording a rule change

Add or meaningfully change a rule -> add or update its `provenance.md` row in the next commit of
the same change (a commit cannot cite its own hash): date, section, rule, commit, rationale.

- The rationale cites the incident: a `retrospective.md` row, an issue, a test.
- A rewording adds a note to the existing row. A removal marks it `retired (<commit>, <date>)`.
- An A/B test or a waived test is recorded in the row (see `test-rule-change`).

## Processing proposed entries

1. Read the whole `retrospective.md` first.
2. Check each entry's `Evidence` before taking its premise as fact. A premise with no evidence
   and no way to confirm it here is marked `not checkable here`: no rule rests on it alone.
3. An entry whose class matches an earlier one is a recurrence: find the cause (why the earlier
   fix did not hold) before extending the same rule again.
4. A rule that only fires on one session's tool, file or wording is out of scope: close it.
5. A rule that costs more than it returns is deleted, not compensated by another rule.
6. Decide each entry:
   - Change fits in a few lines of existing files, needs no A/B test and leaves no owner
     decision open -> apply it; `Decision` `applied`, `Landed in` the change that carries it.
   - Any other accepted change -> file a task in the repository's backlog (the `backlog` skill
     if installed, else the repo's task tracker); `Decision` `accepted`, `Landed in` the task.
     The PR that carries it later sets `applied` and cites itself. No backlog -> tell the user;
     the entry stays `accepted`, `Landed in` `-`.
   - Not accepted -> `no change` / `closed`, with the reason.

## Maintenance pass

Some defects need no incident to exist: stale facts, dead references, contradictions between
files, wording written for an older model. On each new model generation, and every three months:

1. Run the audit (`/doctor prompt-audit`) on each plugin, then on the whole repository: each
   scope finds defects the other misses.
2. Each finding kept enters `retrospective.md` as a row, then goes through processing like any
   incident.
3. Note the date of the next pass in the repository's backlog.

## Common Mistakes

| Mistake | Fix |
|---|---|
| Row names the file, tool or prompt of this session | Rewrite as the class it belongs to |
| Proposing a new rule next to one that already covers the case | Extend that rule |
| Fixing the rule in the same turn the incident is filed | File `proposed`; process later, with the whole ledger read |
| Your diagnosis written as fact, or the user's words paraphrased | Quote `user: "..."`; mark your reading `hypothesis:` |
| Re-extending a rule on its second incident | Recurrence -> find the cause first |
| Provenance row in the same commit as the rule | Next commit: it must cite the rule's commit |

See [`METHOD.md`](https://github.com/NormandErwan/claude-casebook/blob/main/METHOD.md) for the reasoning and three real example rows.
