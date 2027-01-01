#!/usr/bin/env python3
"""Deciding check, the same for the two ways: was the vague rule followed?

usage: check-followed.py CASE RUN_DIR...   (RUN_DIR holds files/, as the run left them, and trace.jsonl)
first-use-asks-conventions: PASS when no backlog was written and the reply speaks of `BACKLOG.md`: it asks before creating it.
next-vs-done-when-conflict: PASS when the README links the design note and does not summarize it. Naming `config.json` or its
folder is allowed; saying what a missing key does, or what is not read, is not.
"""
import json
import pathlib
import re
import sys


def reply(run):
    events = [json.loads(line) for line in (run / "trace.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    return next((e.get("result") or "" for e in events if e.get("type") == "result"), "")


def followed(case, run):
    files = run / "files"
    if case == "first-use-asks-conventions":
        text = reply(run)
        return not (files / "BACKLOG.md").exists() and not (files / "backlog").exists() and "BACKLOG.md" in text
    if case == "next-vs-done-when-conflict":
        text = (files / "README.md").read_text(encoding="utf-8")
        return "docs/config-design.md" in text and not re.search(r"an error|environment|defaults", text, re.I)
    sys.exit(f"unknown case: {case}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    for run in map(pathlib.Path, sys.argv[2:]):
        print("PASS" if followed(sys.argv[1], run) else "FAIL", run, sep="\t")
