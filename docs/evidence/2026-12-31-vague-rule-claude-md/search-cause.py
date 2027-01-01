#!/usr/bin/env python3
"""Why do the bench and `claude -p` differ on A2? Five ways to run the same case, 5 runs of each side by side, 8 times.

usage: search-cause.py WORK_DIR OLD_BENCH   (WORK_DIR: where run-series.py ran its pilots, outside any scratchpad;
       OLD_BENCH: the ab-test-instructions.py of commit a1df11a, which shows the CLAUDE.md by a hook)
bench:  the bench as it is, text in the request
hook:   the bench as it was before #139, text shown by a hook
file:   `claude -p`, real CLAUDE.md, no budget
budget: `claude -p`, real CLAUDE.md, --max-budget-usd 0.03, as in the series: Claude Code then tells the agent its budget
text:   `claude -p`, no CLAUDE.md, text in the request as the bench writes it, no budget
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
CASE, RULES = "first-use-asks-conventions", here / "claude-md/a2.md"
WAYS = ("bench", "hook", "file", "budget", "text")
STOP = 0.95


def request_with_text(work):
    sys.path.insert(0, str(pathlib.Path(s.BENCH[1]).parent))
    from ab_test_instructions import arm_copy
    from ab_test_instructions.cases import read_text, split_prompt
    with arm_copy.ready_arm("preflight", str(work / "arms/rules-18"), CASE, s.FLAGS) as copy:
        return split_prompt(read_text(f"{copy}/evals/{CASE}/prompt.md"))[1].strip()


def start(way, work, out, old, text):
    quiet = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if way in ("bench", "hook"):
        bench, arm = (s.BENCH, "arms/rules-18") if way == "bench" else (["python3", old], "hook-arms/rules-18")
        out.mkdir(parents=True)
        return [subprocess.Popen([*s.CLEAN, *bench, "run", str(work / arm), str(out / "result.json"), "--case", CASE, "--runs", "5",
                                  "--expect-runs", "5", "--max-cost-usd", "0.05", "-j", "5", "--traces", str(work / f"cause-{way}"), *s.FLAGS],
                                 stdout=open(out / "log.txt", "w"), stderr=subprocess.STDOUT)]
    if way == "text":
        runs = []
        for n in range(1, 6):
            files = out / str(n) / "files"
            for folder in (files, out / str(n) / "tmp"):
                folder.mkdir(parents=True)
            subprocess.run(["bash", str(here / f"cases/{CASE}/scaffold.sh")], cwd=files, check=True, **quiet)
            runs.append(subprocess.Popen(
                ["env", f"CLAUDE_CONFIG_DIR={out / str(n) / 'config'}", f"TMPDIR={out / str(n) / 'tmp'}", *s.CLEAN, "env",
                 "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1", "timeout", "600", "claude", "-p", text, "--model", "claude-haiku-5-5",
                 "--max-turns", "30", "--tools", "Task,Edit,Glob,Grep,NotebookEdit,Read,Skill,TaskStop,ToolSearch,Write",
                 "--allowedTools", "Read,Glob,Grep,Edit,Write", "--permission-mode", "dontAsk", "--strict-mcp-config",
                 "--output-format", "stream-json", "--verbose"],
                cwd=files, stdin=subprocess.DEVNULL, stdout=open(out / str(n) / "trace.jsonl", "w"), stderr=subprocess.DEVNULL))
        return runs
    extra = ["--max-budget-usd", "0.03"] if way == "budget" else []
    return [subprocess.Popen([str(s.earlier / "run-claude-p.sh"), str(RULES), str(here / f"cases/{CASE}"), str(out / str(n)), *extra], **quiet)
            for n in range(1, 6)]


def read(work):
    rows = []
    for way in WAYS:
        folders = work.glob(f"cause-{way}/rules-18/*-run/*/with-*") if way in ("bench", "hook") else work.glob(f"cause/*/{way}/[1-5]")
        for folder in sorted(folders):
            events = [json.loads(line) for line in (folder / "trace.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
            end = next((e for e in events if e.get("type") == "result"), {})
            rows.append((way, int(end.get("subtype") == "success" and not end.get("is_error")), int(followed(CASE, folder)),
                         round(end.get("total_cost_usd", 0), 5)))
    return rows


if __name__ == "__main__":
    work, old = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2]
    text = request_with_text(work)
    if not (work / "hook-arms").exists():
        subprocess.run(["python3", old, "build", "--out", str(work / "hook-arms/rules-18"), "--claude-md", str(RULES),
                        "--evals", str(here / "cases")], check=True)
        subprocess.run([*s.CLEAN, "python3", old, "preflight", str(work / "hook-arms/rules-18"), CASE, "--traces", str(work / "cause-hook"),
                        *s.FLAGS], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["cp", "-r", str(work / "traces/rules-18/receipts"), str(work / "cause-receipts")], check=True)
    (work / "cause-bench/rules-18").mkdir(parents=True)
    (work / "cause-receipts").rename(work / "cause-bench/rules-18/receipts")
    for i in range(1, 9):
        if sum(r[3] for r in read(work)) > STOP:
            print("stopped: cost limit")
            break
        started = [p for way in WAYS for p in start(way, work, work / f"cause/s{i}/{way}", old, text)]
        print(f"launch {i}: exits", [p.wait() for p in started], flush=True)
    rows = read(work)
    with open(here / "cause.csv", "w", encoding="utf-8") as f:
        f.write("way,valid,followed,cost_usd\n" + "".join(",".join(map(str, r)) + "\n" for r in rows))
    count = collections.Counter((r[0], r[2]) for r in rows if r[1])
    score = {way: (count[way, 1], count[way, 1] + count[way, 0]) for way in WAYS}
    for way in WAYS:
        a, n = score[way]
        b, m = score["file"]
        low, high = stats.newcombe(a, n, b, m)
        print(f"{way}: {a}/{n}, against file {a / n - b / m:+.0%} [{low:+.0%}, {high:+.0%}], p = {stats.fisher(a, n, b, m):.3g}")
    print(f"{len(rows)} runs, {sum(not r[1] for r in rows)} invalid, ${sum(r[3] for r in rows):.2f}")
