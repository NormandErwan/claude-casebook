"""compare: a report on two arms or more."""
import filecmp
import os
import sys

from ..compared_arms import add_up, check_alike, check_runs, load
from ..compared_models import model_label, model_warnings, models_by_case
from ..deciding import take_deciding
from ..errors import UsageError, die
from ..results import judge_votes, read_summary
from ..second_readings import judge_warnings
from ..significance import LOOKS, decide


def grader_table(arms, labels, names):
    """Passes/runs per case and grader, then per arm."""
    lines = ["| Case | Grader | " + " | ".join(labels) + " |",
             "|---|---|" + "---|" * len(labels)]
    totals = {l: [0, 0] for l in labels}
    for n in names:
        for g in sorted(set().union(*(c[n]["graders"] for _, _, c in arms))):
            cells = []
            for l, _, c in arms:
                p, k = c[n]["graders"].get(g, (0, 0))
                totals[l][0] += p
                totals[l][1] += k
                cells.append(f"{p}/{k}")
            lines.append(f"| {n} | {g} | " + " | ".join(cells) + " |")
    lines.append("| **all** | | " + " | ".join(f"**{p}/{k}**" for p, k in totals.values()) + " |")
    return lines


def arm_table(arms, summaries, arms_models):
    """One row per arm: its errors, denials, score, cost, judge, model and version."""
    lines = ["| Arm | Runs | Errors | Runs with a denial or ungranted tool | Mean score | Cost (USD) | Split judge votes "
             "| FAILs overturned | PASSes overturned | Model | Claude Code |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for (l, d, c), rows, models in zip(arms, summaries, arms_models):
        runs = [r for v in c.values() for r in v["runs"]]
        errs = sum(1 for r in runs if r.get("error"))
        scores = [r["score"] for r in runs if r.get("score") is not None]
        mean = sum(scores) / len(scores) if scores else 0
        votes = [v for r in runs for v in map(judge_votes, r.get("graders") or []) if v]
        split = f"{sum(len(set(v)) > 1 for v in votes)}/{len(votes)}" if votes else "n/a"
        read = [g for r in runs for g in r.get("graders") or [] if "first" in g]
        turned = lambda first: (f"{sum(g['passed'] != first for g in read if g['first'] == first)}"
                                f"/{sum(g['first'] == first for g in read)}")
        fails = turned(False) if votes else "n/a"
        passes = turned(True) if any(row.get("deciding") for row in rows or []) else "n/a"
        cost = d["costUsd"] + sum(row.get("second_judge_usd", 0) for row in rows or [])
        # Denials live in the traces: read `run`'s summary when present. Its rows
        # cover both arms of a with-without result; `Runs` counts `with` alone.
        denied = "n/a"
        if rows is not None:
            denied = sum(1 for r in rows if r.get("arm") == "with" and (r.get("denials") or r.get("ungranted")))
        model = ", ".join(sorted({model_label(*m) for m in models.values()}))
        lines.append(f"| {l} | {len(runs)} | {errs} | {denied} | {mean:.2f} | {cost:.2f} | {split} "
                     f"| {fails} | {passes} | {model} | {d.get('claudeVersion') or 'unknown'} |")
    return lines


def compare(args):
    """Files of the same name are the stages of one arm. Only a deciding check gets a p-value."""
    deciding, args = take_deciding("compare", args)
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
    files = [load(p) for p in paths]
    copies = [f"{p} and {q}" for i, p in enumerate(paths) for j, q in enumerate(paths[:i])
              if files[i][0] == files[j][0] and filecmp.cmp(p, q, shallow=False)]
    if copies:
        die("compare", f"runs given twice, copies of one file: {', '.join(copies)}")
    labels = list(dict.fromkeys(f[0] for f in files))
    if len(labels) < 2:
        die("compare", f"only one arm, {labels[0]}: files of the same name are added up as its stages. Give each arm its own name")
    stages = {l: [i for i, f in enumerate(files) if f[0] == l] for l in labels}
    # Checked file by file, so that a warning names the stage at fault.
    files = [(l if len(stages[l]) == 1 else p, d, c) for p, (l, d, c) in zip(paths, files)]
    names = check_alike(files)
    unstored = [l for l, _, c in files if not all(any(c[n]["definitions"].values()) for n in names)]
    warnings = ([f"WARNING grader texts not stored in {', '.join(unstored)}: only their names were compared"]
                if unstored else [])
    summaries = [read_summary(p) for p in paths]
    models = [models_by_case(d, c, rows) for (_, d, c), rows in zip(files, summaries)]
    warnings += model_warnings([f[0] for f in files], models, names) + judge_warnings(files, summaries)

    arms = [(l, *add_up([files[i] for i in stages[l]], names)) for l in labels]
    check_runs(arms, names)
    arms_rows = []
    for l, d, _ in arms:
        found = [summaries[i] for i in stages[l]]
        whole = all(rows is not None for rows in found)
        arms_rows.append([row for rows in found for row in rows] if whole else None)
        if not whole:  # `arm_table` adds the second judge's price from the rows
            d["costUsd"] += sum(row.get("second_judge_usd", 0) for rows in found for row in rows or [])
    arms_models = [{n: (set().union(*(models[i][n][0] for i in stages[l])), all(models[i][n][1] for i in stages[l])) for n in names}
                   for l in labels]
    verdict = []
    if deciding:
        verdict, more = decide(arms, deciding)
        warnings += more
        big = sorted({n for n in {name.split("/")[0] for name in deciding} & set(names) for _, _, c in files if len(c[n]["runs"]) > min(LOOKS)})
        if big:
            warnings.append(f"WARNING more than {min(LOOKS)} runs of {', '.join(big)} in one launch: runs launched together may pass or fail "
                            "together, and luck then makes a gap more often than the p-value says")
        named = {f"{row['case']}/{check}" for rows in summaries for row in rows or [] for check in row.get("deciding", [])}
        if named != deciding and any(summaries):
            warnings.append(f"WARNING `run` was given {', '.join(sorted(named)) or 'no deciding check'}, not {', '.join(sorted(deciding))}: "
                            "checks chosen after seeing the results make the p-value too low, and their number sets the threshold")
    for warning in warnings:
        print(f"ab-test-instructions compare: {warning}", file=sys.stderr)

    added = [f"{l} = {' + '.join(paths[i] for i in stages[l])}" for l in labels if len(stages[l]) > 1]
    lines = ["Cell = passes/runs.", *(x for a in added for x in ("", a)), *(l for w in warnings for l in ("", w)), *verdict, "",
             *grader_table(arms, labels, names), "", *arm_table(arms, arms_rows, arms_models)]
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"ab-test-instructions compare: wrote {out}")
    if verdict:
        print("\n".join(verdict[1:]))
