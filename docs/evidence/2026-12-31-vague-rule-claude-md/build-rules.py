#!/usr/bin/env python3
"""Turn the skill backlog 0.6.0 into one CLAUDE.md per tested wording: claude-md/{good,a3,b1}.md.

The body of SKILL.md, then its references/ files as sections. Only what speaks of a skill or of its files changes.
usage: build-rules.py   (every replacement must match, else it stops)
"""
import pathlib
import re

here = pathlib.Path(__file__).parent
skill = here / "../../../plugins/backlog/skills/backlog"
ORDER = ("first-use", "external-tracker", "folder-mode", "ids", "plan-fields")
TITLE = {"first-use": "First use: no `BACKLOG.md`", "external-tracker": "External tracker", "folder-mode": "Folder mode",
         "ids": "Ids: other forms, counting, duplicates", "plan-fields": "Plan fields"}


def swap(text, *pairs):
    for old, new in pairs:
        if text.count(old) != 1:
            raise SystemExit(f"{text.count(old)} matches, expected 1: {old!r}")
        text = text.replace(old, new)
    return text


body = (skill / "SKILL.md").read_text(encoding="utf-8").split("---\n", 2)[2].strip() + "\n"
body = swap(body, ("override this skill.", "override these rules."), ("wherever this skill says", "wherever these rules say"),
            (" Format and rules: the `backlog` skill.", ""))
for name in ORDER:
    text = (skill / f"references/{name}.md").read_text(encoding="utf-8").strip() + "\n"
    body += "\n" + re.sub(r"^#", "##", text, flags=re.M)
for name in ORDER:
    body = body.replace(f"`references/{name}.md`", f"the section \"{TITLE[name]}\"")
body = body.replace("in the format of `SKILL.md`", "in the format above").replace("the rest of `SKILL.md`", "the rest of these rules")
body = body.replace("is in `SKILL.md`", "is above").replace("are in `SKILL.md`", "are above").replace("Wherever this skill says", "Wherever these rules say")
left = [line for line in body.splitlines() if re.search(r"SKILL\.md|references/|this skill|`backlog` skill", line)]
if left:
    raise SystemExit("still speaks of the skill:\n" + "\n".join(left))

A3 = (("""- Ask the user each line of the default block, in one message, default first. Give the
  `Extra fields` example `Priority: P1|P2|P3, Area: docs|evals` and the `Ids` forms with one id
  each (`run-evals`,""", """- Check the main conventions with the user if there is any doubt, starting from the default block. `Extra fields` can be
  `Priority: P1|P2|P3, Area: docs|evals`, for example, and `Ids` can take several forms
  (`run-evals`,"""),
      ("it holds the plan-grouping question to ask with the other questions.", "it says how plans are grouped."),
      ("-> ask how\nplans are grouped, with the other first-use questions", "-> settle how\nplans are grouped, with the other conventions"))
B1 = (("- `Next` conflicts with `Done when` -> `Done when` wins; the reply says so in one line.",
       "- When `Next` and `Done when` differ, prefer `Done when` if it makes sense, and mention it in the reply."),
      ("- Following a `Next` that a `Done when` criterion rules out.", "- Following `Next` without looking at `Done when`."))
for name, pairs in (("good", ()), ("a3", A3), ("b1", B1)):
    (here / f"claude-md/{name}.md").write_text(swap(body, *pairs), encoding="utf-8")
