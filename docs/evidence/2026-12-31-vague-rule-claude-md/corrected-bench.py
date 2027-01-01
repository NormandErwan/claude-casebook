#!/usr/bin/env python3
"""Does the corrected bench, git status after the rules, give the rate of the real CLAUDE.md on the two vague rules?

usage: corrected-bench.py run WORK_DIR   (WORK_DIR: a new folder outside any scratchpad)
One pilot of the bench per rule, then 20 launches. In each, 5 runs on the bench and 5 with `claude -p` and the real file
start side by side, for each rule. The agent sees the path of its folder, so the folders have neutral names:
v1 and v2 hold the runs of `claude -p`, on A2 and B1. Writes corrected-bench.csv here.
"""
import collections
import importlib.util
import json
import pathlib
import subprocess
import sys

here = pathlib.Path(__file__).resolve().parent
sys.dont_write_bytecode = True


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


s = load("run_series", here / "run-series.py")
followed = load("check_followed", here / "check-followed.py").followed
stats = load("earlier_analyse", s.earlier / "analyse.py")
RULES = {"A2": ("rules-18", "v1", "a2", "first-use-asks-conventions"), "B1": ("rules-17", "v2", "b1", s.B_CASE)}
LAUNCHES, STOP = 20, 2.05  # dollars: under the $2.20 agreed, for the launch already started


def start(work, rule, i):
    arm, name, text, case = RULES[rule]
    out = work / f"bench/s{i:02d}"
    out.mkdir(parents=True, exist_ok=True)
    runs = [subprocess.Popen([*s.CLEAN, *s.BENCH, "run", str(work / "arms" / arm), str(out / f"{arm}.json"), "--case", case,
                              "--runs", "5", "--expect-runs", "5", "--max-cost-usd", "0.05", "-j", "5",
                              "--traces", str(work / "traces"), *s.FLAGS],
                             stdout=open(out / f"{arm}.log", "w"), stderr=subprocess.STDOUT)]
    return runs + [subprocess.Popen([str(s.earlier / "run-claude-p.sh"), str(here / f"claude-md/{text}.md"), str(here / f"cases/{case}"),
                                     str(work / f"real/s{i:02d}/{name}/{n}")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                   for n in range(1, 6)]


def read(work, kind="run"):
    rows = []
    for rule, (arm, name, _, case) in RULES.items():
        for way, pattern in (("bench", f"traces/{arm}/*-{kind}/{case}/with-*"), ("real", f"real/*/{name}/[1-5]")):
            for folder in sorted(work.glob(pattern)) if way == "bench" or kind == "run" else []:
                events = [json.loads(line) for line in (folder / "trace.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
                end = next((e for e in events if e.get("type") == "result"), {})
                valid = end.get("subtype") == "success" and not end.get("is_error")
                if way == "real":  # the rule file, and no other, was loaded
                    log = folder / "loaded.jsonl"  # missing when the run died at once
                    loaded = [json.loads(line)["file_path"] for line in log.read_text().splitlines() if line.strip()] if log.exists() else []
                    valid = valid and set(loaded) == {str(folder / "files/CLAUDE.md")}
                rows.append((rule, way, int(valid), int(followed(case, folder)),
                             round(end.get("total_cost_usd", 0), 5)))
    return rows


def cost(work):
    return sum(r[-1] for kind in ("pilot", "run") for r in read(work, kind))


def report(rows):
    with open(here / "corrected-bench.csv", "w", encoding="utf-8") as f:
        f.write("rule,way,valid,followed,cost_usd\n" + "".join(",".join(map(str, r)) + "\n" for r in rows))
    count = collections.Counter((r[0], r[1], r[3]) for r in rows if r[2])
    for rule in RULES:
        (a, n), (b, m) = ((count[rule, way, 1], count[rule, way, 1] + count[rule, way, 0]) for way in ("bench", "real"))
        low, high = stats.newcombe(a, n, b, m)
        print(f"{rule}: bench {a}/{n}, real {b}/{m}, gap {a / n - b / m:+.0%} [{low:+.0%}, {high:+.0%}], p = {stats.fisher(a, n, b, m):.3g}")
    print(f"{len(rows)} runs, {sum(not r[2] for r in rows)} invalid, ${sum(r[-1] for r in rows):.2f}")


if __name__ == "__main__":
    if sys.argv[1:2] != ["run"] or len(sys.argv) != 3:
        sys.exit(__doc__)
    work = pathlib.Path(sys.argv[2]).resolve()
    for arm, _, text, case in RULES.values():
        subprocess.run([*s.BENCH, "build", "--out", str(work / "arms" / arm), "--claude-md", str(here / f"claude-md/{text}.md"),
                        "--evals", str(here / "cases")], check=True)
        subprocess.run([*s.CLEAN, *s.BENCH, "preflight", str(work / "arms" / arm), case, "--traces", str(work / "traces"), *s.FLAGS], check=True)
    for i in range(1, LAUNCHES + 1):
        if cost(work) > STOP:
            print("stopped: cost limit")
            break
        started = [p for rule in RULES for p in start(work, rule, i)]
        print(f"launch {i}: exits", [p.wait() for p in started], f"cost ${cost(work):.3f}", flush=True)
    report(read(work))
