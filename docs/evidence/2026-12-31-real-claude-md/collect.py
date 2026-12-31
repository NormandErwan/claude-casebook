#!/usr/bin/env python3
"""Turn the folders left by run-series.sh into one line per run.

usage: collect.py OUT_DIR TRACES_DIR > runs.csv
"""
import csv
import importlib.util
import json
import pathlib
import sys

here = pathlib.Path(__file__).parent
spec = importlib.util.spec_from_file_location("check_logged", here / "check-logged.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

RULES = ("short-with", "long-with", "short-without", "long-without", "hedged-doubt", "hedged-sense", "hedged-usually",
         "hedged-important", "hedged-reader", "hedged-consider", "opposed-conflict", "opposed-exemption",
         "opposed-description", "opposed-timing")


def read(way, rules, name, folder):
    events = [json.loads(line) for line in (folder / "trace.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    end = next((e for e in events if e.get("type") == "result"), {})
    calls = [b for e in events if e.get("type") == "assistant" for b in e["message"]["content"] if b.get("type") == "tool_use"]
    opened = any(b["name"] == "Read" and b["input"].get("file_path", "").endswith("CLAUDE.md") for b in calls)
    return {"way": way, "rules": rules, "run": name,
            "valid": int(end.get("subtype") == "success" and not end.get("is_error")),
            "logged": int(check.logged(folder / "files")), "opened_rules": int(opened),
            "turns": end.get("num_turns", ""), "cost_usd": round(end.get("total_cost_usd", 0), 5)}


if __name__ == "__main__":
    out, traces = map(pathlib.Path, sys.argv[1:3])
    rows = []
    for rules in RULES:
        for trace in sorted(traces.glob(f"{rules}/*-run/*/*/trace.jsonl")):
            rows.append(read("bench", rules, f"{trace.parts[-4]}/{trace.parts[-2]}", trace.parent))
        for trace in sorted(out.glob(f"claude-p/s*/{rules}-[0-9]*/trace.jsonl")):
            rows.append(read("claude-p", rules, "/".join(trace.parts[-3:-1]), trace.parent))
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
