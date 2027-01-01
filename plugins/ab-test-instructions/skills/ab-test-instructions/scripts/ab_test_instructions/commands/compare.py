"""compare: a report on two arms or more."""
import filecmp
import os
import sys
from dataclasses import replace

from ..compared_arms import add_up, check_alike, check_runs, load
from ..compared_models import model_label, model_warnings
from ..deciding import take_deciding
from ..errors import UsageError, die
from ..results import judge_votes
from ..second_readings import judge_warnings
from ..significance import LOOKS, decide


def read_paths(args):
    """(report to write, results to read) of the command line, its flags taken out."""
    unknown = [a for a in args if a.startswith("-")]
    if unknown:
        die("compare", f"unknown flag {', '.join(unknown)}")
    if len(args) < 3:
        raise UsageError
    out, paths = args[0], args[1:]
    if os.path.exists(out):
        die("compare", f"{out} exists: write a new file")
    real = [os.path.realpath(p) for p in paths]
    twice = sorted({p for p, r in zip(paths, real) if real.count(r) > 1})
    if twice:
        die("compare", f"file given twice: {', '.join(twice)}")
    return out, paths


def load_stages(paths):
    """{label: {path: its arm}}: files of the same name are the stages of one arm."""
    results = {p: load(p) for p in paths}
    copies = [f"{p} and {q}" for i, p in enumerate(paths) for q in paths[:i]
              if results[p].label == results[q].label and filecmp.cmp(p, q, shallow=False)]
    if copies:
        die("compare", f"runs given twice, copies of one file: {', '.join(copies)}")
    stages = {}
    for p, result in results.items():
        stages.setdefault(result.label, {})[p] = result
    if len(stages) < 2:
        die("compare", f"only one arm, {next(iter(stages))}: files of the same name are added up as its stages. Give each arm its own name")
    return stages


def text_warnings(files, names):
    """Warnings on the results that do not store the texts of their graders."""
    unstored = [f.label for f in files if not all(any(f.cases[n]["definitions"].values()) for n in names)]
    return ([f"WARNING grader texts not stored in {', '.join(unstored)}: only their names were compared"]
            if unstored else [])


def deciding_warnings(files, names, deciding):
    """Warnings on what makes the p-value of the checks `deciding` too low."""
    out = []
    big = sorted({n for n in {name.split("/")[0] for name in deciding} & set(names) for f in files
                  if len(f.cases[n]["runs"]) > min(LOOKS)})
    if big:
        out.append(f"WARNING more than {min(LOOKS)} runs of {', '.join(big)} in one launch: runs launched together may pass or fail "
                   "together, and luck then makes a gap more often than the p-value says")
    named = {f"{row['case']}/{check}" for f in files for row in f.rows or [] for check in row.get("deciding", [])}
    if named != deciding and any(f.rows for f in files):
        out.append(f"WARNING `run` was given {', '.join(sorted(named)) or 'no deciding check'}, not {', '.join(sorted(deciding))}: "
                   "checks chosen after seeing the results make the p-value too low, and their number sets the threshold")
    return out


def grader_table(arms, names):
    """Passes/runs per case and grader, then per arm."""
    labels = [a.label for a in arms]
    lines = ["| Case | Grader | " + " | ".join(labels) + " |",
             "|---|---|" + "---|" * len(labels)]
    totals = {l: [0, 0] for l in labels}
    for n in names:
        for g in sorted(set().union(*(a.cases[n]["graders"] for a in arms))):
            cells = []
            for a in arms:
                p, k = a.cases[n]["graders"].get(g, (0, 0))
                totals[a.label][0] += p
                totals[a.label][1] += k
                cells.append(f"{p}/{k}")
            lines.append(f"| {n} | {g} | " + " | ".join(cells) + " |")
    lines.append("| **all** | | " + " | ".join(f"**{p}/{k}**" for p, k in totals.values()) + " |")
    return lines


def arm_table(arms):
    """One row per arm: its errors, denials, score, cost, judge, model and version."""
    lines = ["| Arm | Runs | Errors | Runs with a denial or ungranted tool | Mean score | Cost (USD) | Split judge votes "
             "| FAILs overturned | PASSes overturned | Model | Claude Code |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for arm in arms:
        runs = arm.runs()
        errs = sum(1 for r in runs if r.get("error"))
        scores = [r["score"] for r in runs if r.get("score") is not None]
        mean = sum(scores) / len(scores) if scores else 0
        votes = [v for r in runs for v in map(judge_votes, r.get("graders") or []) if v]
        split = f"{sum(len(set(v)) > 1 for v in votes)}/{len(votes)}" if votes else "n/a"
        read = [g for r in runs for g in r.get("graders") or [] if "first" in g]
        turned = lambda first: (f"{sum(g['passed'] != first for g in read if g['first'] == first)}"
                                f"/{sum(g['first'] == first for g in read)}")
        fails = turned(False) if votes else "n/a"
        passes = turned(True) if any(row.get("deciding") for row in arm.rows or []) else "n/a"
        # Denials live in the traces: read `run`'s summary when present. Its rows
        # cover both arms of a with-without result; `Runs` counts `with` alone.
        denied = "n/a"
        if arm.rows is not None:
            denied = sum(1 for r in arm.rows if r.get("arm") == "with" and (r.get("denials") or r.get("ungranted")))
        model = ", ".join(sorted({model_label(*m) for m in arm.models.values()}))
        lines.append(f"| {arm.label} | {len(runs)} | {errs} | {denied} | {mean:.2f} | {arm.run_cost + arm.second_judge_cost:.2f} | {split} "
                     f"| {fails} | {passes} | {model} | {arm.version} |")
    return lines


def compare(args):
    """Files of the same name are the stages of one arm. Only a deciding check gets a p-value."""
    deciding, args = take_deciding("compare", args)
    out, paths = read_paths(args)
    stages = load_stages(paths)
    # Checked file by file, so that a warning names the stage at fault.
    by_path = {p: replace(result, label=p) if len(results) > 1 else result
               for results in stages.values() for p, result in results.items()}
    files = [by_path[p] for p in paths]
    names = check_alike(files)
    arms = [add_up(label, list(results.values()), names) for label, results in stages.items()]
    check_runs(arms, names)

    warnings = text_warnings(files, names) + model_warnings(files, names) + judge_warnings(files)
    verdict = []
    if deciding:
        verdict, more = decide(arms, deciding)
        warnings += more + deciding_warnings(files, names, deciding)
    for warning in warnings:
        print(f"ab-test-instructions compare: {warning}", file=sys.stderr)

    added = [f"{label} = {' + '.join(results)}" for label, results in stages.items() if len(results) > 1]
    lines = ["Cell = passes/runs.", *(x for a in added for x in ("", a)), *(l for w in warnings for l in ("", w)), *verdict, "",
             *grader_table(arms, names), "", *arm_table(arms)]
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"ab-test-instructions compare: wrote {out}")
    if verdict:
        print("\n".join(verdict[1:]))
