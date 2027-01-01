"""What the verdicts of the second judge change in a comparison."""
from .results import judge_votes, to_read


def count_second_verdicts(d, rows):
    """Replace, in the result `d`, each verdict that the second judge read by its own, in `rows`.
    Marks each FAIL of the judge, and each PASS on a deciding check: `first`, that verdict."""
    listed = {(row["case"], row["arm"], row["run"], v["check"]): v.get("second")
              for row in rows or [] if "judge_fails" in row for v in to_read(row)}
    for c in d["cases"]:
        for arm, runs in c["arms"].items():
            for i, r in enumerate(runs):
                graders, changed = r.get("graders") or [], False
                for g in graders:
                    key = (c["name"], arm, i, g["name"])
                    if judge_votes(g) and (not g["passed"] or key in listed):
                        g["first"], g["second"] = g["passed"], listed.get(key)
                        if g["second"]:
                            g["passed"] = g["second"]["passed"]
                        changed |= g["passed"] != g["first"] and g.get("scored", True)
                scored = [g for g in graders if g.get("scored", True)]
                total = sum(g.get("weight", 1) for g in scored)
                if total and r.get("score") is not None and changed:
                    r["score"] = sum(g.get("weight", 1) for g in scored if g["passed"]) / total


def judge_warnings(arms, summaries):
    """Warnings on the verdicts that the second judge should have read and did not, on arms
    that it did not read alike, and on arms read by different second judges."""
    marked = {l: [g for case in c.values() for r in case["runs"] for g in r.get("graders") or [] if "first" in g]
              for l, _, c in arms}
    judges = {l: {g["second"]["judge"] for g in gs if g["second"]} for l, gs in marked.items()}
    out = []
    for first, what in ((False, "FAILs of the judge"), (True, "PASSes of the judge on the deciding checks")):
        left = {l: sum(g["first"] == first and not g["second"] for g in gs) for l, gs in marked.items()}
        if any(left.values()):
            out.append(f"WARNING {what} not read again by a second judge, counted as they are ("
                       + ", ".join(f"{l}: {n}" for l, n in left.items() if n) + "): run `regrade` on these results; if the first judge was not Haiku, name a stronger one with `--second-judge`")
    if len(set().union(*judges.values())) > 1:
        out.append("WARNING second judges differ: " + ", ".join(f"{l}: {' + '.join(sorted(j))}" for l, j in judges.items() if j))
    # An arm whose PASSes alone are read again can only lose some: the gap would be biased.
    named = {l: {f"{row['case']}/{check}" for row in rows or [] for check in row.get("deciding", [])}
             for (l, _, _), rows in zip(arms, summaries)}
    if len({frozenset(x) for x in named.values()}) > 1:
        out.append("WARNING deciding checks differ, so the PASSes were not read again alike ("
                   + ", ".join(f"{l}: {' + '.join(sorted(x)) or 'none'}" for l, x in named.items())
                   + "): run `regrade --deciding CASE/CHECK` on the results that lack one")
    elif not any(named.values()) and any(judge_votes(g) and g.get("first", g["passed"]) for _, _, c in arms for case in c.values()
                                         for r in case["runs"] for g in r.get("graders") or []):
        out.append("WARNING no deciding check named to `run`, so no PASS of the judge was read a second time: if this comparison decides, "
                   "run `regrade --deciding CASE/CHECK` on every result")
    return out
