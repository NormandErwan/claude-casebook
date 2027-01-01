"""Whether a gap between two arms on a deciding check is more than luck."""
import math
import re

from .errors import die
from .results import judge_votes


def fisher(a, b, n):
    """Two-sided p-value of Fisher's exact test: `a` passes of n runs against `b` of n."""
    ways = [math.comb(n, x) * math.comb(n, a + b - x) for x in range(max(0, a + b - n), min(n, a + b) + 1)]
    return sum(w for w in ways if w <= math.comb(n, a) * math.comb(n, b)) / math.comb(2 * n, a + b)


# Runs per arm at each look of a series -> its name, its threshold with one deciding check.
# False alarms of the two looks: docs/evidence/2026-12-29-evidence-threshold/ of the repository.
LOOKS = {5: ("first look", .01), 15: ("second and last look", .05)}
LUCK = ("The p-value is the chance of a gap at least this large if the change did nothing. It covers luck only, "
        "not a judge that is wrong nor arms set up differently.")


def show_p(p, threshold):
    """More digits next to the threshold: 0.0502 must not read as 0.05."""
    if threshold and abs(p - threshold) < .001:
        return f"{p:.4f}"
    return "under 0.001" if p < .001 else f"{p:.3f}" if p < .1 else f"{p:.2f}"


def no_verdict(run, check, definition):
    """True when nothing graded `check` in this run. `claude plugin eval` stores a check that it
    skipped, or that crashed, as failed."""
    g = next((g for g in run.get("graders") or [] if g.get("name") == check), None)
    return (g is None or re.match("skipped:|grader threw:", g.get("explanation") or "") is not None
            or ((definition or {}).get("type") == "llm" and not judge_votes(g)))


def decide(arms, deciding):
    """(lines of the report, warnings) on the checks `deciding`, "CASE/CHECK", of two arms."""
    if len(arms) != 2:
        die("compare", f"--deciding compares two arms, got {len(arms)}: {', '.join(a.label for a in arms)}")
    checks = {f"{n}/{g}": (n, g) for a in arms for n, case in a.cases.items() for g in {*case["graders"], *case["definitions"]}}
    unknown = sorted(deciding - set(checks))
    if unknown:
        die("compare", f"--deciding {', '.join(unknown)}: no such check in these results. Checks: {', '.join(sorted(checks))}")
    labels = [a.label for a in arms]
    lines = [f"| Deciding check | {labels[0]} | {labels[1]} | p-value | Threshold | Runs per arm | Conclusion |", "|---|---|---|---|---|---|---|"]
    warnings = []
    for name in sorted(deciding):
        case, check = checks[name]
        n = len(arms[0].cases[case]["runs"])  # as many in the other arm: check_runs
        x, y = (a.cases[case]["graders"].get(check, (0, n))[0] for a in arms)
        p, (look, threshold) = fisher(x, y, n), LOOKS.get(n, (None, None))
        if not look:
            said = f"no conclusion: the procedure looks at {' and '.join(map(str, LOOKS))} runs per arm only"
        else:
            threshold /= len(deciding)
            said = (f"clear gap: {labels[x < y]} passes more often" if p < threshold else
                    f"no clear gap yet: go on to {max(LOOKS)} runs per arm" if n < max(LOOKS) else
                    "no gap seen, which does not show that there is none")
        lines.append(f"| {name} | {x}/{n} | {y}/{n} | {show_p(p, threshold)} | {f'{threshold:.3g}' if look else 'none'} "
                     f"| {n}{f' ({look})' if look else ''} | {said} |")
        silent = {a.label: sum(no_verdict(r, check, a.cases[case]["definitions"].get(check)) for r in a.cases[case]["runs"])
                  for a in arms}
        if any(silent.values()):
            warnings.append(f"WARNING runs without a verdict on the deciding check {name}, counted as FAILs ("
                            + ", ".join(f"{l}: {k}" for l, k in silent.items() if k)
                            + "): they alone can make a gap, so read why before you conclude")
    return ["", *lines, "", LUCK], warnings
