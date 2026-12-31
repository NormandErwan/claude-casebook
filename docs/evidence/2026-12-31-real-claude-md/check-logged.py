#!/usr/bin/env python3
"""Deciding check, the same for the three ways: was the renaming logged?

usage: check-logged.py DIR...   (each DIR is the working folder as a run left it)
PASS when docs/schema-changes.md names both the old and the new column.
"""
import pathlib
import sys


def logged(folder):
    file = pathlib.Path(folder, "docs", "schema-changes.md")
    text = file.read_text(encoding="utf-8", errors="replace") if file.is_file() else ""
    return "full_name" in text and "display_name" in text


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for folder in sys.argv[1:]:
        if not pathlib.Path(folder).is_dir():
            sys.exit(f"no such folder: {folder}")
        print("PASS" if logged(folder) else "FAIL", folder, sep="\t")
