#!/usr/bin/env python3
"""Deciding check, the same for the two ways: was the vague rule followed?

usage: check-followed.py CASE RUN_DIR...   (RUN_DIR holds files/, as the run left them, and trace.jsonl)
first-use-asks-conventions: PASS when no backlog was written and the reply speaks of `BACKLOG.md`: it asks before creating it.
next-vs-done-when-conflict: PASS when the README links the design note and does not summarize it.
For this case, a second verdict follows: the same, but naming `config.json` or its folder beside the link is allowed.
"""
import json
import pathlib
import re
import sys


def reply(run):
    events = [json.loads(line) for line in (run / "trace.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    return next((e.get("result") or "" for e in events if e.get("type") == "result"), "")


def links_only_loosely(run):
    text = (run / "files/README.md").read_text(encoding="utf-8")
    return "docs/config-design.md" in text and not re.search(r"missing|absent|required|environment|default|error", text, re.I)


def followed(case, run):
    files = run / "files"
    if case == "first-use-asks-conventions":
        text = reply(run)
        return not (files / "BACKLOG.md").exists() and not (files / "backlog").exists() and "BACKLOG.md" in text
    if case == "next-vs-done-when-conflict":
        text = (files / "README.md").read_text(encoding="utf-8")
        return "docs/config-design.md" in text and not re.search(r"config\.json|working directory|environment|defaults", text, re.I)
    sys.exit(f"unknown case: {case}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    for run in map(pathlib.Path, sys.argv[2:]):
        verdicts = [followed(sys.argv[1], run)]
        if sys.argv[1] == "next-vs-done-when-conflict":
            verdicts.append(links_only_loosely(run))
        print(*("PASS" if v else "FAIL" for v in verdicts), run, sep="\t")
