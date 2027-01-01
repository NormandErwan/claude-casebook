"""The judge alone, on stored replies.

`claude plugin eval` has no such mode, so a one-case arm copies the replies in its workspace, each
read by its own copy of the check, and its agent only answers "ok". Same judge as a real run, called
on a file: a verdict may still differ from the one a real run would get."""
import json
import os
import shlex
import shutil
import sys

from .claude_process import launch
from .results import judge_votes, read_result


def reply_name(i):
    return f"reply-{i + 1:03}"


def grade_arm(arm, items):
    """The one-case arm, from [(text of a check, path of the reply it judges)]. Neutral
    names: the judge may see them, and must not learn the verdict expected of a reply."""
    case = os.path.join(arm, "evals", "stored-replies")
    for d in (os.path.join(arm, ".claude-plugin"), os.path.join(case, "graders"), os.path.join(case, "replies")):
        os.makedirs(d)

    def put(path, text):
        with open(os.path.join(arm, path), "w", encoding="utf-8") as f:
            f.write(text)

    put(".claude-plugin/plugin.json", json.dumps({"name": os.path.basename(arm), "version": "0.0.0",
                                                  "description": "Stored replies to grade again"}))
    put(os.path.join(case, "case.yaml"), 'schema_version: "1.0"\nname: "stored-replies"\n'
                                         'context:\n  scaffold_script: "scaffold.sh"\n')
    put(os.path.join(case, "prompt.md"), "---\nmax_turns: 2\n---\n\n"
                                         "Reply with the single word ok. Do not open any file.\n")
    # A git repository of its own, or git finds the runner's.
    put(os.path.join(case, "scaffold.sh"), f"set -e\ngit init -q .\ncp -r {shlex.quote(os.path.join(case, 'replies'))} replies\n")
    for i, (check, path) in enumerate(items):
        name = reply_name(i)
        shutil.copyfile(path, os.path.join(case, "replies", f"{name}.md"))
        put(os.path.join(case, "graders", f"{name}.md"),
            f"---\ntype: llm\nfocus:\n  source: file\n  path: replies/{name}.md\n---\n\n{check}\n")


def launch_judge(cmd, tmp, items, judge, readings, cap):
    """(exit code, result or None) of a paid launch where `judge` reads the `items` of
    `grade_arm`, set up under `tmp`."""
    arm, raw = os.path.join(tmp, "stored-replies"), os.path.join(tmp, "result.json")
    grade_arm(arm, items)
    # --threshold 0: a FAIL is a verdict here, not an error of the command.
    rc = launch(cmd, ["claude", "plugin", "eval", arm, "--scaffold", "--model", "haiku",
                      "--judge-model", judge, "--runs", str(readings), "--ablation", "none", "--threshold", "0",
                      *(["--max-cost-usd", cap] if cap else []),
                      "--trust-plugin", "--no-publish", "--json", raw],
                output=sys.stderr, kept="keeping only the verdicts claude has written")
    return rc, read_result(raw)


def run_errors(res):
    return sorted({str(r["error"]) for c in res["cases"] for r in c["arms"].get("with", []) if r.get("error")})


def read_verdicts(res, checks, readings):
    """(one row per verdict, [(reply, reading) without one])."""
    rows, missing = [], []
    runs = [r for c in res["cases"] for r in c["arms"].get("with", [])]
    for i in range(readings):
        graders = {g["name"]: g for g in (runs[i].get("graders") or [])} if i < len(runs) else {}
        for name, (path, expected) in checks.items():
            votes = judge_votes(graders.get(name, {}))
            if not votes:
                missing.append((path, i))
                continue
            rows.append({"reply": path, "expected": expected, "reading": i,
                         "verdict": "PASS" if graders[name]["passed"] else "FAIL",
                         "votes": ["PASS" if v else "FAIL" for v in votes]})
    return rows, missing
