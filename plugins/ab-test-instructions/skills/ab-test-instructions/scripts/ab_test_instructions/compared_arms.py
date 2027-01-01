"""The arms that `compare` reads, and whether their scores count the same thing."""
import json
import os

from .errors import die
from .results import read_summary
from .second_readings import count_second_verdicts


def load(path):
    with open(path) as f:
        d = json.load(f)
    count_second_verdicts(d, read_summary(path))
    cases = {}
    for c in d["cases"]:
        runs = c["arms"].get("with", [])
        # Denominator = all runs: an errored run (no grader result) is a fail.
        names = {g["name"] for r in runs for g in r.get("graders", [])}
        graders = {g: (sum(any(x["name"] == g and x["passed"] for x in r.get("graders", []))
                           for r in runs), len(runs)) for g in names}
        # What each grader checks; an older result may list names only, in its runs.
        definitions = {g["name"]: g for g in c.get("graders") or []} or {g: None for g in names}
        cases[c["name"]] = {"graders": graders, "definitions": definitions, "runs": runs,
                            "model": c.get("model")}
    return os.path.splitext(os.path.basename(path))[0], d, cases


def ablation(d):
    """The --ablation mode of a result; one without `suite` shows it by its arms."""
    mode = (d.get("suite") or {}).get("ablation")
    return mode or ("with-without" if any("without" in c["arms"] for c in d["cases"]) else "none")


def check_alike(arms):
    """The case names of `load`ed arms; refuses arms whose scores do not count the same thing."""
    names = sorted(set().union(*(a[2] for a in arms)))
    missing = [(l, n) for l, _, c in arms for n in names if n not in c]
    if missing:
        die("compare", f"cases missing from an arm: {missing[:5]}")
    modes = [ablation(d) for _, d, _ in arms]
    if len(set(modes)) > 1:
        die("compare", "--ablation differs, so the scores do not count the same graders: "
                       + ", ".join(f"{a[0]}: {m}" for a, m in zip(arms, modes)))
    for n in names:
        defs = [(l, c[n]["definitions"]) for l, _, c in arms if c[n]["definitions"]]
        for l, other in defs[1:]:
            first = defs[0][1]
            changed = sorted(g for g in {*first, *other} if g not in first or g not in other
                             or (first[g] and other[g] and first[g] != other[g]))
            if changed:
                die("compare", f"case {n}: graders differ between {defs[0][0]} and {l}: {', '.join(changed)}. "
                               "Run both arms with the same graders")
    return names


def check_runs(arms, names):
    """Refuse arms with different numbers of runs of a case."""
    odd = [f"{n}: " + ", ".join(f"{l} {len(c[n]['runs'])}" for l, _, c in arms)
           for n in names if len({len(c[n]["runs"]) for _, _, c in arms}) > 1]
    if odd:
        die("compare", f"the arms have different numbers of runs ({'; '.join(odd)}): give as many of each, every stage included")


def add_up(files, names):
    """One arm from the `load`ed results of its stages."""
    cases = {}
    for n in names:
        parts = [c[n] for _, _, c in files]
        runs = [r for part in parts for r in part["runs"]]
        graders = {g: (sum(part["graders"].get(g, (0, 0))[0] for part in parts), len(runs)) for part in parts for g in part["graders"]}
        cases[n] = {**parts[0], "graders": graders, "runs": runs}
    versions = sorted({d.get("claudeVersion") or "unknown" for _, d, _ in files})
    return {"costUsd": sum(d["costUsd"] for _, d, _ in files), "claudeVersion": " + ".join(versions)}, cases
