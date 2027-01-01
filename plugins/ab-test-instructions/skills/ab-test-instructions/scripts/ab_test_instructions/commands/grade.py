"""grade: the judge reads stored replies with one check."""
import json
import os
import re
import sys
import tempfile

from ..cases import frontmatter
from ..errors import UsageError, die
from ..flags import parse_flags
from ..judge_launch import launch_judge, read_verdicts, reply_name, run_errors
from ..temp_dirs import move_tmpdir

GRADE_FLAGS = ("--pass", "--fail", "--replies", "--judge-model", "--runs", "--max-cost-usd")


def read_check(path):
    """The text of a check read by the judge; refuses any other type of grader."""
    with open(path, encoding="utf-8-sig") as f:
        text = f.read()
    head = frontmatter(text)
    kind = re.search(r"""^type[ \t]*:[ \t]*["']?(\w+)""", head, re.M)
    if not kind or kind[1] != "llm":
        die("grade", f"{path} is not read by the judge: its frontmatter needs `type: llm`")
    other = [k for k in re.findall(r"^([\w-]+)[ \t]*:", head, re.M) if k not in ("type", "name", "weight")]
    if other:
        print(f"ab-test-instructions grade: WARNING {', '.join(other)} of {path} not used: "
              "the judge reads the stored reply and the text of the check only", file=sys.stderr)
    body = re.sub(r"\A---[ \t]*\n.*?^---[ \t]*$", "", text, count=1, flags=re.S | re.M).strip()
    if not body:
        die("grade", f"{path} has no text for the judge")
    return body


def stored_replies(opts):
    """[(path, verdict it deserves or None)], from the three folder flags."""
    found = []
    for flag, expected in (("--pass", "PASS"), ("--fail", "FAIL"), ("--replies", None)):
        for d in opts.get(flag, []):
            if not os.path.isdir(d):
                die("grade", f"{flag} {d}: not a directory")
            names = sorted(n for n in os.listdir(d) if not n.startswith("."))
            odd = [n for n in names if not n.endswith((".md", ".txt")) or not os.path.isfile(os.path.join(d, n))]
            if odd:
                die("grade", f"{flag} {d}: only .md and .txt files, one per reply; found {', '.join(odd[:5])}")
            if not names:
                die("grade", f"{flag} {d}: no reply in it")
            found += [(os.path.join(d, n), expected) for n in names]
    if not found:
        die("grade", "give the stored replies: --pass DIR, --fail DIR or --replies DIR")
    return found


def print_verdicts(rows):
    def show(r):
        reading = f"  (reading {r['reading'] + 1})" if any(x["reading"] for x in rows) else ""
        print(f"  {r['verdict']}  {' '.join(r['votes'])}  {r['reply']}{reading}")

    for r in rows:
        show(r)
    known = [r for r in rows if r["expected"]]
    if not known:
        return
    wrong = [r for r in known if r["verdict"] != r["expected"]]
    fails = sum(r["verdict"] == "FAIL" for r in wrong)
    s = lambda n, word: f"{n} wrong {word}{'' if n == 1 else 'es' if word == 'PASS' else 's'}"
    print(f"ab-test-instructions grade: {len(wrong)} of {len(known)} verdicts wrong"
          + (f": {s(fails, 'FAIL')}, {s(len(wrong) - fails, 'PASS')}" if wrong else ""))
    for r in wrong:
        show(r)


def read_options(flags):
    """{flag: [values]} of the flags of `grade`, its defaults added; refuses any other form."""
    opts = parse_flags(flags)
    unknown = [f for f in opts if f not in GRADE_FLAGS]
    if unknown:
        die("grade", f"unknown flag {', '.join(unknown)}")
    if flags and not flags[0].startswith("-"):
        die("grade", f"{flags[0]} before the first flag: give each folder with --pass, --fail or --replies")
    for name in ("--pass", "--fail", "--replies"):
        if name in opts and not all(opts[name] or [""]):
            die("grade", f"{name} needs a folder")
    opts = {"--max-cost-usd": [None], "--judge-model": ["haiku"], "--runs": ["1"], **opts}
    if len(opts["--max-cost-usd"]) != 1:
        die("grade", "--max-cost-usd takes one value")
    if len(opts["--judge-model"]) != 1 or not opts["--judge-model"][0]:
        die("grade", "--judge-model takes one value")
    if len(opts["--runs"]) != 1 or not re.fullmatch(r"[1-9][0-9]*", opts["--runs"][0]):
        die("grade", "--runs N: a whole number above 0")
    return opts


def grade(args):
    if len(args) < 2 or any(a.startswith("-") for a in args[:2]):
        raise UsageError
    grader, out = args[:2]
    opts = read_options(args[2:])
    (judge,), (cap,), readings = opts["--judge-model"], opts["--max-cost-usd"], int(opts["--runs"][0])
    if os.path.lexists(out):
        die("grade", f"{out} exists: give another name")
    check, replies = read_check(grader), stored_replies(opts)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    move_tmpdir()
    print(f"ab-test-instructions grade: {len(replies)} replies x {readings} "
          f"reading{'s' if readings > 1 else ''}, judge {judge}", flush=True)
    with tempfile.TemporaryDirectory(prefix="ab-test-grade-") as tmp:
        rc, res = launch_judge("grade", tmp, [(check, path) for path, _ in replies], judge, readings, cap)
    if res is None:
        die("grade", f"no result from claude plugin eval (exit {rc}): see its output above")
    rows, missing = read_verdicts(res, {reply_name(i): r for i, r in enumerate(replies)}, readings)
    errors = run_errors(res)
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"judge": judge, "claude_version": res.get("claudeVersion"), "cost_usd": res.get("costUsd"),
                   "check": check, "run_errors": errors, "verdicts": rows}, f, ensure_ascii=False, indent=1)
    print_verdicts(rows)
    print(f"ab-test-instructions grade: ${res.get('costUsd') or 0:.3f} -> {out}")
    problems = [f"run error, do not trust these verdicts: {e}" for e in errors]
    problems += [f"no verdict for {p} (reading {i + 1})" for p, i in missing]
    if problems:
        sys.exit("\n".join(f"ab-test-instructions grade: {p}" for p in problems))
    if rc == 130:  # interrupted, though every verdict was written
        sys.exit(rc)
