#!/usr/bin/env python3
"""Which gap can a series of eval runs show, and how often would it miss it? Free: exact computation.

Usage, from the repository root: python3 docs/evidence/2026-12-29-evidence-threshold/threshold.py
Tests: test_threshold.py, beside this file.
"""
import functools
from math import comb, exp, lgamma

RATES = [i / 100 for i in range(101)]
SIZES = (5, 10, 15, 20, 30, 40, 60)
DROPS = ((1, 0), (1, .2), (1, .5), (.9, .5), (.9, .7), (1, .8))
# (share of good replies failed, share of bad replies passed), from docs/evidence/2026-12-30-stronger-judge/
JUDGES = {"Perfect judge": (0, 0), "Haiku": (18 / 235, 7 / 97), "Haiku, its FAILs read again by Sonnet": (1 / 235, 7 / 97),
          "Sonnet": (2 / 235, 4 / 97), "Haiku on one unclear check": (5 / 11, 0)}


@functools.lru_cache(None)
def p_value(a, n, b, m):
    """Fisher's exact test, two-sided: a passes of n against b of m."""
    total = a + b
    weight = lambda x: comb(n, x) * comb(m, total - x)
    seen, xs = weight(a), range(max(0, total - m), min(n, total) + 1)
    return sum(weight(x) for x in xs if weight(x) <= seen) / comb(n + m, total)


def batch_law(n, p, rho):
    """Law of the passes of n runs whose results correlate by rho (beta-binomial; rho 0: binomial)."""
    if not rho or p in (0, 1):
        return [comb(n, k) * p**k * (1 - p) ** (n - k) for k in range(n + 1)]
    a, b = p * (1 - rho) / rho, (1 - p) * (1 - rho) / rho
    log_beta = lambda x, y: lgamma(x) + lgamma(y) - lgamma(x + y)
    return [comb(n, k) * exp(log_beta(k + a, n - k + b) - log_beta(a, b)) for k in range(n + 1)]


@functools.lru_cache(None)
def passes_law(n, p, rho=0, batches=1):
    """Law of the passes of n runs launched in equal batches."""
    assert n % batches == 0
    one, law = batch_law(n // batches, p, rho), [1]
    for _ in range(batches):
        law = [sum(law[i] * one[k - i] for i in range(len(law)) if 0 <= k - i < len(one))
               for k in range(len(law) + len(one) - 1)]
    return law


def seen(n, m, p, q, alpha, rho=0, batches=1):
    """Chance that p_value < alpha, in either direction, for true rates p and q."""
    x, y = passes_law(n, p, rho, batches), passes_law(m, q, rho, batches)
    return sum(x[a] * y[b] for a in range(n + 1) for b in range(m + 1) if p_value(a, n, b, m) < alpha)


@functools.lru_cache(None)
def worst_false_alarm(n, m, alpha):
    return max(seen(n, m, p, p, alpha) for p in RATES)


def looks(p, q, plan, rho=0, batch=5):
    """A series that stops at the first clear gap. `plan`: (runs added per version, threshold)
    of each look, the runs being launched in batches of `batch`, or all those of a look together (None).
    Returns (chance of seeing the gap, mean runs per version)."""
    going, found, runs, n = {(0, 0): 1}, 0, 0, 0
    for more, alpha in plan:
        x, y = (passes_law(more, rate, rho, more // (batch or more)) for rate in (p, q))
        runs += more * sum(going.values())
        n += more
        after = {}
        for (a, b), w in going.items():
            for c in range(more + 1):
                for d in range(more + 1):
                    if w * x[c] * y[d]:
                        key = a + c, b + d
                        after[key] = after.get(key, 0) + w * x[c] * y[d]
        clear = {k for k in after if p_value(k[0], n, k[1], n) < alpha}
        found += sum(after[k] for k in clear)
        going = {k: w for k, w in after.items() if k not in clear}
    return found, runs


def chosen(cases=1):
    """The plan of the procedure chosen on 2026-12-30: 5 runs, then 15 in all."""
    return (5, .01 / cases), (10, .05 / cases)


def staged(p, q, alpha, stages, rho=0, step=5):
    """`looks` every `step` runs, at most `stages` times, always at the threshold `alpha`."""
    return looks(p, q, ((step, alpha),) * stages, rho, step)


def judged(p, judge):
    """Pass rate the judge reports for a true rate p."""
    wrong_fail, wrong_pass = judge
    return p * (1 - wrong_fail) + (1 - p) * wrong_pass


def holm(values):
    """Corrected p-values of several cases tested at once."""
    out, last = [0] * len(values), 0
    for rank, i in enumerate(sorted(range(len(values)), key=values.__getitem__)):
        last = out[i] = min(1, max(last, values[i] * (len(values) - rank)))
    return out


def runs_needed(p, q, alpha, power=.8, limit=200):
    """Fewest runs per version from which the gap is seen at least `power` of the time.
    The chance is not steady from one n to the next, so the five sizes after it must hold too."""
    ok = 0
    for n in range(3, limit):
        ok = ok + 1 if seen(n, n, p, q, alpha) >= power else 0
        if ok == 6:
            return n - 5
    return None


def table(head, rows):
    print("| " + " | ".join(head) + " |\n|" + "---|" * len(head))
    for r in rows:
        print("| " + " | ".join(map(str, r)) + " |")
    print()


def pct(x):
    return "over 99 %" if .995 <= x < 1 - 1e-9 else "under 1 %" if 1e-9 < x < .005 else f"{x:.0%}".replace("%", " %")


if __name__ == "__main__":
    name = lambda d: f"{d[0]:.0%} to {d[1]:.0%}".replace("%", " %")
    print("## p-values\n")
    table(["Passes", "p"], [(f"{a} of {n} against {b} of {m}", f"{p_value(a, n, b, m):.3f}") for a, n, b, m in
          ((5, 5, 0, 5), (5, 5, 1, 5), (4, 5, 0, 5), (5, 5, 2, 5), (4, 5, 1, 5), (10, 10, 5, 10), (10, 10, 4, 10), (9, 10, 3, 10),
           (5, 5, 0, 1), (5, 5, 0, 2), (5, 5, 0, 3), (10, 10, 0, 1), (10, 10, 0, 2))])
    for alpha in (.05, .01):
        print(f"## p < {alpha}: chance of a false alarm (worst true rate), then of seeing a drop\n")
        table(["Runs per version", "False alarm", *map(name, DROPS)],
              [(n, f"{worst_false_alarm(n, n, alpha):.1%}".replace("%", " %"), *(pct(seen(n, n, *d, alpha)) for d in DROPS)) for n in SIZES])
    print("## Runs per version to see a drop at least 80 % of the time\n")
    table(["Drop", "p < 0.05", "p < 0.01"], [(name(d), *(runs_needed(*d, a) for a in (.05, .01))) for d in DROPS])
    print("## Stages of 5 runs per version, stopped once p is under the threshold\n")
    for alpha in (.05, .01):
        rows = []
        for stages in (1, 2, 3, 4):
            cells = [staged(*d, alpha, stages) for d in DROPS]
            rows.append((f"{stages} ({5 * stages} runs at most)", f"{max(staged(p, p, alpha, stages)[0] for p in RATES):.1%}".replace("%", " %"),
                         f"{staged(.5, .5, alpha, stages, .1)[0]:.1%}".replace("%", " %"), *(f"{pct(f)}, {r:.1f} runs" for f, r in cells)))
        print(f"p < {alpha}\n")
        table(["Stages", "False alarm, worst rate", "at 50 %, runs of a stage correlated by 0.1", *map(name, DROPS)], rows)
    print("## When to look, up to 15 runs per version, and 20 runs at once\n")
    one = lambda x: f"{x:.1%}".replace("%", " %")
    plans = {"5, 10, 15 at 0.05": ((5, .05),) * 3, "15 at once, 0.05": ((15, .05),), "5 at 0.01, then 15 in all at 0.05 (chosen)": chosen(),
             "20 at once, 0.05": ((20, .05),)}
    table(["Procedure", "False alarm, worst rate", "at 50 %, runs of a batch of 5 correlated by 0.1", "the same, all runs of a look in one batch", *map(name, DROPS)],
          [(label, one(max(looks(p, p, plan)[0] for p in RATES)), one(looks(.5, .5, plan, .1)[0]),
            one(looks(.5, .5, plan, .1, None)[0]), *("{}, {:.1f} runs".format(pct(f), r) for f, r in (looks(*d, plan) for d in DROPS)))
           for label, plan in plans.items()])
    print("The chosen procedure, one look at a time, worst rate: " + ", ".join(
        f"{n} runs at {a}: {one(worst_false_alarm(n, n, a))}" for n, a in ((5, .01), (15, .05))))
    print("Seen with it: " + ", ".join(f"{p:.0%} to {q:.0%}: {pct(looks(p, q, chosen())[0])}" for p, q in ((1, .6), (.7, .3), (.7, 1))) + "\n")
    print("## Several deciding cases, thresholds divided by their number: chance of seeing 100 % to 50 % on one of them\n")
    table(["Cases", "Chosen procedure", "3 stages, 0.05", "4 stages, 0.01"],
          [(k, pct(looks(1, .5, chosen(k))[0]), pct(staged(1, .5, .05 / k, 3)[0]), pct(staged(1, .5, .01 / k, 4)[0])) for k in (1, 2, 3, 6)])
    print("## Runs of one batch that vary together: false alarms at p < 0.05 and 0.01, true rate 50 %, 20 runs per version\n")
    table(["Correlation", "1 batch of 20", "2 of 10", "4 of 5", "10 of 2"],
          [(r, *(" / ".join(pct(seen(20, 20, .5, .5, a, r, k)) for a in (.05, .01)) for k in (1, 2, 4, 10))) for r in (0, .1, .3)])
    print("The same with 5 and 10 runs per version in one batch\n")
    table(["Correlation", "5 runs", "10 runs"],
          [(r, *(" / ".join(pct(seen(n, n, .5, .5, a, r)) for a in (.05, .01)) for n in (5, 10))) for r in (0, .1, .3)])
    print("## Several cases, both texts identical: chance of at least one false alarm, worst true rate\n")
    table(["Cases", "5 runs, p < 0.05", "10 runs", "20 runs", "corrected p of 5 of 5 against 0 of 5 on one case"],
          [(k, *(pct(1 - (1 - worst_false_alarm(n, n, .05)) ** k) for n in (5, 10, 20)),
            f"{holm([p_value(5, 5, 0, 5)] + [1] * (k - 1))[0]:.3f}") for k in (1, 3, 6, 7, 10)])
    print("## Judge that makes mistakes, as often on both versions: chance of seeing a drop with the chosen procedure\n")
    table(["Judge", *map(name, DROPS)],
          [(j, *(pct(looks(judged(p, e), judged(q, e), chosen())[0]) for p, q in DROPS)) for j, e in JUDGES.items()])
