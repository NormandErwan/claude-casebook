"""The arms that `compare` reads, and whether their scores count the same thing."""
import json
import os
from dataclasses import dataclass

from .compared_models import models_by_case
from .errors import die
from .results import read_summary
from .second_readings import count_second_verdicts


@dataclass
class ArmResult:
    """One result of an arm, or the results of its stages added up."""
    label: str
    cases: dict  # {name: {"graders": {name: (passes, runs)}, "definitions", "runs", "model"}}
    models: dict  # {case: (models, sure)}, see `models_by_case`
    rows: list  # of the summary of `run`, None without one
    ablation: str
    version: str  # of Claude Code
    run_cost: float
    second_judge_cost: float

    def runs(self):
        return [r for case in self.cases.values() for r in case["runs"]]


def load(path):
    """The arm of one result, its verdicts replaced by those of the second judge."""
    with open(path) as f:
        d = json.load(f)
    rows = read_summary(path)
    count_second_verdicts(d, rows)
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
    return ArmResult(label=os.path.splitext(os.path.basename(path))[0], cases=cases, models=models_by_case(d, cases, rows),
                     rows=rows, ablation=ablation(d), version=d.get("claudeVersion") or "unknown",
                     run_cost=d.get("costUsd"), second_judge_cost=sum(row.get("second_judge_usd", 0) for row in rows or []))


def ablation(d):
    """The --ablation mode of a result; one without `suite` shows it by its arms."""
    mode = (d.get("suite") or {}).get("ablation")
    return mode or ("with-without" if any("without" in c["arms"] for c in d["cases"]) else "none")


def check_alike(arms):
    """The case names of the `arms`; refuses arms whose scores do not count the same thing."""
    names = sorted(set().union(*(a.cases for a in arms)))
    missing = [(a.label, n) for a in arms for n in names if n not in a.cases]
    if missing:
        die("compare", f"cases missing from an arm: {missing[:5]}")
    if len({a.ablation for a in arms}) > 1:
        die("compare", "--ablation differs, so the scores do not count the same graders: "
                       + ", ".join(f"{a.label}: {a.ablation}" for a in arms))
    for n in names:
        defs = [(a.label, a.cases[n]["definitions"]) for a in arms if a.cases[n]["definitions"]]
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
    odd = [f"{n}: " + ", ".join(f"{a.label} {len(a.cases[n]['runs'])}" for a in arms)
           for n in names if len({len(a.cases[n]["runs"]) for a in arms}) > 1]
    if odd:
        die("compare", f"the arms have different numbers of runs ({'; '.join(odd)}): give as many of each, every stage included")


def add_up(label, stages, names):
    """One arm from the results of its stages."""
    cases = {}
    for n in names:
        parts = [s.cases[n] for s in stages]
        runs = [r for part in parts for r in part["runs"]]
        graders = {g: (sum(part["graders"].get(g, (0, 0))[0] for part in parts), len(runs)) for part in parts for g in part["graders"]}
        cases[n] = {**parts[0], "graders": graders, "runs": runs}
    return ArmResult(label=label, cases=cases,
                     models={n: (set().union(*(s.models[n][0] for s in stages)), all(s.models[n][1] for s in stages)) for n in names},
                     # A stage without summary leaves the denials of the arm unknown.
                     rows=[row for s in stages for row in s.rows] if all(s.rows is not None for s in stages) else None,
                     ablation=stages[0].ablation, version=" + ".join(sorted({s.version for s in stages})),
                     run_cost=sum(s.run_cost for s in stages), second_judge_cost=sum(s.second_judge_cost for s in stages))
