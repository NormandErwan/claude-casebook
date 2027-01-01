"""The agent runs a launch would make, against the number announced."""
import json
import os
import re
import sys

from .arm import has_claude_md
from .cases import case_matches, case_names
from .errors import die
from .flags import parse_flags, take_flag

SINGLE_FLAGS = ("--case", "--runs", "--expect-runs", "--ablation", "--max-cost-usd", "--model")


def positive_int(opts, name, why):
    v = opts.get(name)
    if not v:
        die("run", f"set {name} N: {why}")
    if not re.fullmatch(r"[1-9][0-9]*", v[0]):
        die("run", f"{name} {v[0]!r}: a whole number above 0")
    return int(v[0])


def check_countable(arm, opts):
    """Refuse a launch whose cases this script cannot count."""
    for name in ("--tag", "--eval-dir"):
        if name in opts:
            die("run", f"{name}: this script cannot count its cases; filter with --case")
    with open(os.path.join(arm, ".claude-plugin", "plugin.json")) as f:
        manifest = json.load(f)
    if "evals" in manifest or "evals" in (manifest.get("experimental") or {}):
        die("run", "plugin.json sets its own evals dir: this script cannot count its cases")


def check_single(flags, opts):
    """Refuse a flag given twice, or with two values: plugin eval would drop one."""
    for name in SINGLE_FLAGS:
        n = sum(f.split("=")[0] == name for f in flags)
        if n > 1:
            hint = "; select several cases with one glob, e.g. --case 'top-*'" if name == "--case" else ""
            die("run", f"{name} given {n} times: plugin eval keeps only the last{hint}")
        if n and len(opts[name]) != 1:
            die("run", f"{name} takes one value, got {opts[name]}")


def check_count(arm, flags):
    """Refuse unless --expect-runs is what the launch would make; returns
    (that count, the case names, flags without --expect-runs)."""
    opts = parse_flags(flags)
    check_countable(arm, opts)
    check_single(flags, opts)
    runs = positive_int(opts, "--runs", "each case's own `runs` may differ from what you announced")
    if "--expect-runs" not in opts:
        die("run", "set --expect-runs N: the agent runs you announced (cases x runs x arms)")
    ablation = opts.get("--ablation", ["none"])[0]
    if ablation not in ("none", "with-without"):
        die("run", f"--ablation {ablation!r}: none or with-without")
    arms = 2 if ablation == "with-without" else 1
    names, pattern = case_names(arm), opts.get("--case", [""])[0]
    picked = [n for n in names if case_matches(pattern, n)]
    if not picked:
        die("run", f"--case {pattern!r} matches no case (wildcards: * and ? only); "
                   f"cases: {', '.join(names) or 'none'}")
    total = len(picked) * runs * arms
    s = lambda n, word: f"{n} {word}{'' if n == 1 else 's'}"
    plan = (f"{s(len(picked), 'case')} x {s(runs, 'run')} x {s(arms, 'arm')} = {total}: "
            f"{', '.join(picked)}")
    if opts["--expect-runs"][0] != str(total):
        die("run", f"--expect-runs {opts['--expect-runs'][0]}, but this would launch {plan}")
    if ablation == "with-without" and has_claude_md(arm):
        die("run", "--ablation with-without: the runs without the plugin would receive the CLAUDE.md too, since it is in the "
                   "request. Build a second arm without --claude-md, and run both")
    print(f"ab-test-instructions run: {plan}", flush=True)
    return total, picked, take_flag(flags, "--expect-runs")[1]


def check_gap(expected, res, out):
    """After the run: say it loudly when the result `res`, read from `out`, holds another count."""
    partial = res.get("partial")
    got = sum(len(runs) for c in res["cases"] for runs in c["arms"].values())
    if got == expected:
        return False
    print(f"ab-test-instructions run: WARNING expected {expected} runs, {got} in {out}"
          f"{' (marked partial)' if partial else ''}. Usual cause: the cost cap stopped the run. "
          "The result is kept, but its scores do not cover the announced runs.", file=sys.stderr)
    return True
