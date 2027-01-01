#!/usr/bin/env python3
"""Read the runs of the series, then compare the two ways.

usage: analyse.py collect WORK_DIR > runs.csv
       analyse.py compare runs.csv
"""
import csv
import importlib.util
import json
import pathlib
import sys

here = pathlib.Path(__file__).resolve().parent
earlier = here.parent / "2026-12-31-real-claude-md"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


series, followed = load("run_series", here / "run-series.py"), load("check_followed", here / "check-followed.py").followed
logged, stats = load("check_logged", earlier / "check-logged.py").logged, load("earlier_analyse", earlier / "analyse.py")


def read(way, arm, run, folder):
    _, text, case, _ = series.TEXTS[arm]
    events = [json.loads(line) for line in (folder / "trace.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    end = next((e for e in events if e.get("type") == "result"), {})
    valid = end.get("subtype") == "success" and not end.get("is_error")
    if way == "claude -p":
        loaded = folder / "loaded.jsonl"
        valid = valid and loaded.exists() and str(folder / "files/CLAUDE.md") in loaded.read_text(encoding="utf-8")
    passed = logged(folder / "files") if case == "rename-column" else followed(case, folder)
    return {"way": way, "text": text, "run": run, "valid": int(valid), "followed": int(passed),
            "turns": end.get("num_turns", ""), "cost_usd": f"{end.get('total_cost_usd', 0):.5f}"}


def collect(work):
    rows = []
    for arm in series.TEXTS:
        for trace in sorted(work.glob(f"traces/{arm}/*-run/*/*/trace.jsonl")):
            rows.append(read("bench", arm, f"{trace.parts[-4]}/{trace.parts[-2]}", trace.parent))
        for trace in sorted(work.glob(f"claude-p/{arm}/s*/trace.jsonl")):
            rows.append(read("claude -p", arm, trace.parts[-2], trace.parent))
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


def compare(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    groups = {text: (text,) for _, text, _, _ in series.TEXTS.values()}
    groups["VAGUE RULES TOGETHER (main result)"] = ("b1", "a2")
    for label, texts in groups.items():
        count = []
        for way in ("bench", "claude -p"):
            mine = [r["followed"] == "1" for r in rows if r["way"] == way and r["text"] in texts and r["valid"] == "1"]
            count += [sum(mine), len(mine)]
        a, n, b, m = count
        low, high = stats.newcombe(a, n, b, m)
        print(f"{label}: bench {a}/{n}, claude -p {b}/{m}, gap {a / n - b / m:+.1%} [{low:+.1%}, {high:+.1%}], p = {stats.fisher(a, n, b, m):.3g}")
    for way in ("bench", "claude -p"):
        mine = [r for r in rows if r["way"] == way]
        print(f"{way}: {len(mine)} runs, {sum(r['valid'] == '0' for r in mine)} invalid, ${sum(float(r['cost_usd']) for r in mine):.2f}")


if __name__ == "__main__":
    {"collect": lambda p: collect(pathlib.Path(p).resolve()), "compare": compare}[sys.argv[1]](sys.argv[2])
