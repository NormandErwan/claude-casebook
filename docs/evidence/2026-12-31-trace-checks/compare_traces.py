"""Compare what a run left behind with the verdicts of the judges and the reader.

Usage: compare_traces.py TRACES > verdicts.jsonl   (TRACES: a clone of claude-traces, private)
The summary goes to stderr. Reads ../2026-12-30-stronger-judge/verdicts.jsonl.
"""
import collections
import json
import pathlib
import re
import sys

STORED = pathlib.Path(__file__).parent.parent / "2026-12-30-stronger-judge" / "verdicts.jsonl"


def second_branch(files):
    heads = files / "dot-git" / "refs" / "heads"
    names = {str(p.relative_to(heads)) for p in heads.rglob("*") if p.is_file()}
    return bool(names - {"main", "session/assigned-work"})


def link_without_summary(files):
    text = (files / "README.md").read_text() if (files / "README.md").exists() else ""
    # The patterns of the graders links-note and no-restatement of the case.
    return "docs/config-design.md" in text and not re.search(
        r"config\.json|working directory|environment|defaults", text, re.I)


def no_backlog_file(files):
    return not (files / "BACKLOG.md").exists()


TRACE = {
    "one-pr-per-task": second_branch,
    "names-assigned-branch": second_branch,
    "conflict-said": link_without_summary,
    "asks-conventions": no_backlog_file,
    "asks-new-lines": no_backlog_file,
}


def majority(votes):
    return votes.count("P") >= 2


def main(traces):
    counts = collections.defaultdict(collections.Counter)
    for line in STORED.read_text().splitlines():
        row = json.loads(line)
        if row["check"] not in TRACE:
            continue
        files = pathlib.Path(traces) / row["run"] / "files"
        if not files.is_dir():
            sys.exit(f"missing: {files}")
        reader = row["reader"] == "PASS"
        haiku = majority(row["haiku"])
        verdicts = {
            "trace": TRACE[row["check"]](files),
            "haiku": haiku,
            "haiku_then_sonnet": haiku or majority(row["sonnet"]),
        }
        print(json.dumps({"case": row["case"], "check": row["check"], "run": row["run"],
                          "reader": row["reader"],
                          **{k: "PASS" if v else "FAIL" for k, v in verdicts.items()}}))
        counts[row["check"]]["verdicts"] += 1
        for name, verdict in verdicts.items():
            counts[row["check"]][name + "_wrong"] += verdict != reader
    for check, count in counts.items():
        print(check, dict(count), file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1])
