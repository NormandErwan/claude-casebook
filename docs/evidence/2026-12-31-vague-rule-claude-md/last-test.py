#!/usr/bin/env python3
"""The last test: which detail of the text in the request changes A2, and does the old hook match the real file on B1?

usage: last-test.py capture|run WORK_DIR OLD_BENCH
WORK_DIR: outside any scratchpad, with the arms rules-17 and rules-18 that run-series.py builds.
OLD_BENCH: the ab-test-instructions.py of commit a1df11a, which shows the CLAUDE.md by a hook.
capture: writes the first request of each way in WORK_DIR/last-capture, with the commands of the test; no model is called.
run: one pilot of each bench, then 8 launches. In each, 5 runs of every way of a part start side by side.

A2, `claude -p`, text in the request (v1 to v4): text, title, file, status. See test-plan.md, "Last test".
B1 (v5 to v7): bench, hook, real (`claude -p` with the real CLAUDE.md, no budget).
The agent sees the path of its folder, so the folders have the neutral names.
"""
import collections
import importlib.util
import json
import pathlib
import shutil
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
sys.path.insert(0, str(pathlib.Path(s.BENCH[1]).parent))
from ab_test_instructions import arm_copy, dry_run  # noqa: E402
from ab_test_instructions.cases import read_text, split_prompt  # noqa: E402

followed = load("check_followed", here / "check-followed.py").followed
stats = load("earlier_analyse", s.earlier / "analyse.py")
A2, B1 = "first-use-asks-conventions", s.B_CASE
WAYS = {"text": ("v1", A2), "title": ("v2", A2), "file": ("v3", A2), "status": ("v4", A2),
        "bench": ("v5", B1), "hook": ("v6", B1), "real": ("v7", B1)}
PARTS = (("text", "title", "file", "status"), ("bench", "hook", "real"))
STOP = 1.35  # dollars: under the $1.50 agreed, for the 35 runs of a launch already started
STATUS = """<system-reminder>
As you answer the user's questions, you can use the following context:
# gitStatus
This is the git status at the start of the conversation. Note that this status is a snapshot in time, and will not update during the conversation.

Current branch: main

Main branch (you will usually use this for PRs): main

Git user: Eval

Status:
(clean)

Recent commits:
{commit}

Claude Code attached this context automatically; it isn't part of the user's message. It describes the user's own account and workspace, so they don't need it reported back.
</system-reminder>"""


def rules_and_request(work):
    """The A2 text and the request of the case, as the bench writes them."""
    with arm_copy.ready_arm("preflight", str(work / "arms/rules-18"), A2, s.FLAGS) as copy:
        sent = split_prompt(read_text(f"{copy}/evals/{A2}/prompt.md"))[1].strip()
    request = split_prompt(read_text(str(here / f"cases/{A2}/prompt.md")))[1].strip()
    assert sent.endswith(request) and sent.count("Contents of CLAUDE.md ") == 1
    return sent[:-len(request)].rstrip(), request


def claude_p(way, out, rules, request):
    """(command, folder) of one run of A2 with the text in the request."""
    files = out / "files"
    for folder in (files, out / "tmp"):
        folder.mkdir(parents=True)
    quiet = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "check": True, "cwd": files}
    subprocess.run(["bash", str(here / f"cases/{A2}/scaffold.sh")], **quiet)
    env, extra = [], []
    if way == "title":
        rules = rules.replace("Contents of CLAUDE.md ", f"Contents of {files / 'CLAUDE.md'} ")
    if way == "file":
        shutil.copyfile(here / "claude-md/a2.md", files / "CLAUDE.md")
        subprocess.run(["git", "add", "CLAUDE.md"], **quiet)
        subprocess.run(["git", "commit", "-q", "--amend", "--no-edit"], **quiet)
        env = ["CLAUDE_CODE_DISABLE_CLAUDE_MDS=1"]
    if way == "status":
        commit = subprocess.run(["git", "log", "--oneline", "-1"], cwd=files, check=True, capture_output=True, text=True).stdout.strip()
        rules += "\n" + STATUS.format(commit=commit)
        extra = ["--settings", '{"includeGitInstructions":false}']
    return ["env", f"CLAUDE_CONFIG_DIR={out / 'config'}", f"TMPDIR={out / 'tmp'}", *s.CLEAN, "env",
            "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1", *env, "timeout", "600", "claude", "-p", f"{rules}\n\n{request}",
            "--model", "claude-haiku-5-5", "--max-turns", "30",
            "--tools", "Task,Edit,Glob,Grep,NotebookEdit,Read,Skill,TaskStop,ToolSearch,Write",
            "--allowedTools", "Read,Glob,Grep,Edit,Write", "--permission-mode", "dontAsk", "--strict-mcp-config",
            "--output-format", "stream-json", "--verbose", *extra], files


def real(out):
    return [str(s.earlier / "run-claude-p.sh"), str(here / "claude-md/b1.md"), str(here / f"cases/{B1}"), str(out)]


def bench(way, work, old):
    return (s.BENCH, work / "arms/rules-17") if way == "bench" else (["python3", old], work / "hook-arms/rules-17")


def preflight(way, work, old, traces):
    script, arm = bench(way, work, old)
    return [*s.CLEAN, *script, "preflight", str(arm), B1, "--traces", str(traces), *s.FLAGS]


def start(way, work, launch, old, text):
    out = work / "last" / launch / WAYS[way][0]
    quiet = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if way in ("bench", "hook"):
        script, arm = bench(way, work, old)
        out.mkdir(parents=True)
        return [subprocess.Popen([*s.CLEAN, *script, "run", str(arm), str(out / "result.json"), "--case", B1, "--runs", "5",
                                  "--expect-runs", "5", "--max-cost-usd", "0.05", "-j", "5", "--traces", str(work / f"last-{way}"),
                                  *s.FLAGS], stdout=open(out / "log.txt", "w"), stderr=subprocess.STDOUT)]
    if way == "real":
        return [subprocess.Popen(real(out / str(n)), **quiet) for n in range(1, 6)]
    runs = []
    for n in range(1, 6):
        command, folder = claude_p(way, out / str(n), *text)
        runs.append(subprocess.Popen(command, cwd=folder, stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                     stdout=open(out / str(n) / "trace.jsonl", "w")))
    return runs


def read(work, kind="run"):
    rows = []
    for way, (name, case) in WAYS.items():
        in_bench = way in ("bench", "hook")
        folders = work.glob(f"last-{way}/rules-17/*-{kind}/*/with-*" if in_bench else f"last/*/{name}/[1-5]")
        for folder in sorted(folders) if in_bench or kind == "run" else []:
            events = [json.loads(line) for line in (folder / "trace.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
            end = next((e for e in events if e.get("type") == "result"), {})
            valid = end.get("subtype") == "success" and not end.get("is_error")
            if way == "real":  # the rule file, and no other, was loaded
                loaded = [json.loads(line)["file_path"] for line in (folder / "loaded.jsonl").read_text().splitlines() if line.strip()]
                valid = valid and set(loaded) == {str(folder / "files/CLAUDE.md")}
            rows.append((way, int(valid), int(followed(case, folder)), round(end.get("total_cost_usd", 0), 5)))
    return rows


def cost(work):
    return sum(r[3] for kind in ("pilot", "run") for r in read(work, kind))


def build_hook_arm(work, old):
    if not (work / "hook-arms").exists():
        subprocess.run(["python3", old, "build", "--out", str(work / "hook-arms/rules-17"), "--claude-md", str(here / "claude-md/b1.md"),
                        "--evals", str(here / "cases")], check=True)


def capture(work, old, text):
    saved, parse = [], dry_run.conversation
    dry_run.conversation = lambda body: saved.append(body) or parse(body)
    out = work / "last-capture"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir()
    for way, (name, case) in WAYS.items():
        saved.clear()
        folder = out / name / "1"
        if way in ("bench", "hook"):
            command, cwd = preflight(way, work, old, folder / "traces"), None
        else:
            command, cwd = (real(folder), None) if way == "real" else claude_p(way, folder, *text)
        said = dry_run.dry_run(command, cwd=cwd)[1]
        request = split_prompt(read_text(str(here / f"cases/{case}/prompt.md")))[1].strip()
        # `run-claude-p.sh` and the benches also send requests of other kinds: keep the first that holds the whole task.
        body = next((json.loads(b) for b in saved if json.dumps(request)[1:-1].encode() in b or request.encode() in b), None)
        if body is None:
            sys.exit(f"{way}: no request captured. Last lines:\n{said}")
        blocks = [("system", b["text"]) for b in body["system"]] + parse(json.dumps(body).encode())
        rest = {k: v for k, v in body.items() if k not in ("messages", "system", "metadata")}
        (out / f"{way}.txt").write_text("".join(f"## {r}\n{t}\n" for r, t in blocks) + json.dumps(rest, indent=1), encoding="utf-8")
        print(f"== {way}")
        for role, t in blocks:
            marks = [m for m in ("# gitStatus", "Contents of ", "OVERRIDE", "skills are available", "# Environment", request) if m in t]
            print(f"   {role:9} {len(t):6}", [m[:22] for m in marks])


def report(rows):
    with open(here / "last-test.csv", "w", encoding="utf-8") as f:
        f.write("way,valid,followed,cost_usd\n" + "".join(",".join(map(str, r)) + "\n" for r in rows))
    count = collections.Counter((r[0], r[2]) for r in rows if r[1])
    for part, reference in zip(PARTS, ("text", "real")):
        b, m = count[reference, 1], count[reference, 1] + count[reference, 0]
        for way in part:
            a, n = count[way, 1], count[way, 1] + count[way, 0]
            low, high = stats.newcombe(a, n, b, m)
            print(f"{way}: {a}/{n}, against {reference} {a / n - b / m:+.0%} [{low:+.0%}, {high:+.0%}], p = {stats.fisher(a, n, b, m):.3g}")
    print(f"{len(rows)} runs, {sum(not r[1] for r in rows)} invalid, ${sum(r[3] for r in rows):.2f}")


if __name__ == "__main__":
    step, work, old = sys.argv[1], pathlib.Path(sys.argv[2]).resolve(), str(pathlib.Path(sys.argv[3]).resolve())
    text = rules_and_request(work)
    build_hook_arm(work, old)
    if step == "capture":
        capture(work, old, text)
        sys.exit()
    for way in ("bench", "hook"):
        subprocess.run(preflight(way, work, old, work / f"last-{way}"), check=True)
    for i in range(1, 9):
        if cost(work) > STOP:
            print("stopped: cost limit")
            break
        for part in PARTS:
            started = [p for way in part for p in start(way, work, f"s{i}", old, text)]
            print(f"launch {i}, {'/'.join(part)}: exits", [p.wait() for p in started], flush=True)
        print(f"  cost so far ${cost(work):.3f}", flush=True)
    report(read(work))
