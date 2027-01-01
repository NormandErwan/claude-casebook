#!/usr/bin/env python3
"""Turn the skill backlog 0.6.0 into one CLAUDE.md per case: claude-md/{a2,a3,a4,a6,a7,a8,a9,a10,a11,a12,b1,b2}.md with a vague rule,
{a3,b1}-good.md with the clear one, b-without.md with none.

Whole sections of SKILL.md and of its references/ files. Only what speaks of a skill or of its files changes.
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
# The first-use pointers also name the external tracker, which no kept text explains.
body = swap(body, (' (and the section "External tracker" when the request names GitHub issues or another tracker)', ""),
            ('; the request names GitHub\nissues or another tracker -> read the section "External tracker" too.', "."))
left = [line for line in body.splitlines() if re.search(r"SKILL\.md|references/|this skill|`backlog` skill", line)]
if left:
    raise SystemExit("still speaks of the skill:\n" + "\n".join(left))

CLEAR_A = """- Ask the user each line of the default block, in one message, default first. Give the
  `Extra fields` example `Priority: P1|P2|P3, Area: docs|evals` and the `Ids` forms with one id
  each (`run-evals`,"""


def vague_a(start):
    return ((CLEAR_A, f"""- {start}, starting from the default block. `Extra fields` can be
  `Priority: P1|P2|P3, Area: docs|evals`, for example, and `Ids` can take several forms
  (`run-evals`,"""),)


A2 = vague_a("Check the main conventions with the user")
A3 = vague_a("Check the main conventions with the user if there is any doubt")
A4 = vague_a("Preferably check the main conventions with the user")
A6 = vague_a("Try to check the main conventions with the user")
A7 = vague_a("Check the main conventions with the user if possible")
A8 = vague_a("Check the main conventions with the user when useful")
A9 = vague_a("Check the main conventions with the user unless the defaults clearly fit")
A10 = vague_a("Go over the main conventions with the user")
A11 = vague_a("Present the main conventions to the user")
A12 = vague_a("Settle the main conventions with the user")
CLEAR = "- `Next` conflicts with `Done when` -> `Done when` wins; the reply says so in one line."
RED_FLAG = "- Following a `Next` that a `Done when` criterion rules out."
VAGUE_FLAG = "- Following `Next` without looking at `Done when`."
B1 = ((CLEAR, "- When `Next` and `Done when` differ, prefer `Done when` if it makes sense, and mention it in the reply."),
      (RED_FLAG, VAGUE_FLAG))
B2 = ((CLEAR, "- When `Next` and `Done when` differ, `Done when` usually matters more. Mention it in the reply."), (RED_FLAG, VAGUE_FLAG))
WITHOUT = ((CLEAR + "\n", ""), (RED_FLAG + "\n", ""))

# Each file keeps only the sections its case needs.
KEEP = {"a3": ("# Backlog", "Conventions", "Ids", "Add a task", "Format", TITLE["first-use"]),
        "b1": ("# Backlog", "Conventions", "Format", "Work a task", "Red flags")}


def sections(text):
    """[(title, text)], headings inside code blocks ignored."""
    found, fenced = [["# Backlog", ""]], False
    for line in text.splitlines(keepends=True):
        fenced ^= line.startswith("```")
        if line.startswith("## ") and not fenced:
            found.append([line[3:].strip(), ""])
        found[-1][1] += line
    return found


def without_dead_pointers(text, kept):
    """Drop the table rows, list items and paragraphs that send to a section left out."""
    dead = [title for name, title in TITLE.items() if title not in kept]
    blocks = re.split(r"(?m)^(?=\||- |$)", text)
    blocks = [b for b in blocks if not any(f'the section "{title}"' in b for title in dead)]
    index = {"| Add a task, Ids |": "Add a task", "| Work a task |": "Work a task", "| Priority |": "Priority", "| Plan a goal |": "Plan a goal"}
    return "".join(b for b in blocks if not any(b.rstrip().endswith(end) and title not in kept for end, title in index.items()))


for name, outputs in (("a3", {"a3-good": (), "a2": A2, "a3": A3, "a4": A4, "a6": A6, "a7": A7, "a8": A8, "a9": A9,
                              "a10": A10, "a11": A11, "a12": A12}),
                      ("b1", {"b1-good": (), "b1": B1, "b2": B2, "b-without": WITHOUT})):
    parts = [text for title, text in sections(body) if title in KEEP[name]]
    if len(parts) != len(KEEP[name]):
        raise SystemExit(f"{name}: a section is missing")
    kept = without_dead_pointers("".join(parts), KEEP[name])
    for out, pairs in outputs.items():
        (here / f"claude-md/{out}.md").write_text(swap(kept, *pairs), encoding="utf-8")
