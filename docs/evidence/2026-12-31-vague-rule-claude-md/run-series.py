#!/usr/bin/env python3
"""Run the series: each text on the bench and with `claude -p`, 5 runs each way side by side per launch.

usage: run-series.py pilot|series WORK_DIR   (WORK_DIR: outside any scratchpad; series needs the pilots)
Leaves WORK_DIR/{arms,traces,bench,claude-p}. Launches of one text follow each other, three texts run in parallel.
Stops launching when the runs so far cost more than STOP.
"""
import concurrent.futures
import json
import pathlib
import subprocess
import sys

here = pathlib.Path(__file__).resolve().parent
earlier = here.parent / "2026-12-31-real-claude-md"
BENCH = ["python3", str(here.parents[2] / "plugins/ab-test-instructions/skills/ab-test-instructions/scripts/ab-test-instructions.py")]
CLEAN = [str(earlier / "clean-env.sh")]
FLAGS = ["--model", "claude-haiku-5-5", "--judge-model", "claude-haiku-5-5", "--scaffold", "--trust-plugin", "--no-publish",
         "--allow-tools", "Read", "Glob", "Grep", "Edit", "Write"]
B_CASE = "next-vs-done-when-conflict"
# name of the arm, which the agent could see: (folder, CLAUDE.md, case, launches of 5 each way)
TEXTS = {
    "rules-17": (here, "b1", B_CASE, 20),
    "rules-18": (here, "a2", "first-use-asks-conventions", 20),
    "rules-13": (earlier, "short-without", "rename-column", 4),
    "rules-14": (earlier, "short-with", "rename-column", 4),
    "rules-15": (here, "b-without", B_CASE, 4),
    "rules-16": (here, "b1-good", B_CASE, 4),
}
STOP = 4.30  # dollars: under the $4.50 agreed, for the launches already started


def spent(work):
    total = 0
    for trace in [*work.glob("traces/*/*/*/*/trace.jsonl"), *work.glob("claude-p/*/*/trace.jsonl")]:
        for line in trace.read_text(encoding="utf-8").splitlines():
            if '"total_cost_usd"' in line:
                total += json.loads(line).get("total_cost_usd", 0)
    return total


def claude_p(work, arm, name):
    folder, text, case, _ = TEXTS[arm]
    out = work / "claude-p" / arm / name
    return subprocess.Popen([str(earlier / "run-claude-p.sh"), str(folder / f"claude-md/{text}.md"), str(folder / f"cases/{case}"),
                             str(out), "--max-budget-usd", "0.03"], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)


def finish(work, arm, name, bench, others):
    log = bench.communicate()[0]
    (work / f"bench/{arm}-{name}.log").write_text(log, encoding="utf-8")
    exits = [p.communicate()[1].strip()[-200:] + f" exit {p.returncode}" for p in others]
    print(arm, TEXTS[arm][1], name, "bench:", log.strip().splitlines()[-1][-90:], "| claude -p:", ", ".join(exits), flush=True)


def pilot(work, arm):
    folder, text, case, _ = TEXTS[arm]
    subprocess.run([*BENCH, "build", "--out", str(work / "arms" / arm), "--claude-md", str(folder / f"claude-md/{text}.md"),
                    "--evals", str(folder / "cases")], check=True, stdout=subprocess.DEVNULL)
    bench = subprocess.Popen([*CLEAN, *BENCH, "preflight", str(work / "arms" / arm), case, "--traces", str(work / "traces"), *FLAGS],
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    finish(work, arm, "pilot", bench, [claude_p(work, arm, "pilot")])


def series(work, arm):
    _, _, case, launches = TEXTS[arm]
    for i in range(1, launches + 1):
        if spent(work) > STOP:
            print(arm, f"stopped before launch {i}: cost limit", flush=True)
            return
        out = work / f"bench/s{i:02d}"
        out.mkdir(parents=True, exist_ok=True)
        bench = subprocess.Popen([*CLEAN, *BENCH, "run", str(work / "arms" / arm), str(out / f"{arm}.json"), "--case", case, "--runs", "5",
                                  "--expect-runs", "5", "--max-cost-usd", "0.10", "-j", "5", "--traces", str(work / "traces"), *FLAGS],
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        finish(work, arm, f"s{i:02d}", bench, [claude_p(work, arm, f"s{i:02d}-{n}") for n in range(1, 6)])


if __name__ == "__main__":
    step, work = {"pilot": pilot, "series": series}[sys.argv[1]], pathlib.Path(sys.argv[2]).resolve()
    (work / "bench").mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        for job in [pool.submit(step, work, arm) for arm in TEXTS]:
            job.result()
    print(f"cost so far ${spent(work):.3f}")
