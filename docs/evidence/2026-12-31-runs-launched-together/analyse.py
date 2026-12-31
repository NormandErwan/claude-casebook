"""Figures of README.md, from verdicts.csv (one row per run, 1 = the rule was followed). python3 analyse.py"""
import csv
import random
import sys
from datetime import datetime
from itertools import combinations
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "2026-12-29-evidence-threshold"))
import threshold  # noqa: E402

ROWS = list(csv.DictReader(Path(__file__).with_name("verdicts.csv").open()))
WORDINGS = ("A3", "A5", "B1", "B2")
JUDGES = ("reader", "bench")
rng = random.Random(20261231)


def fisher(a, m, b, n):
    """Two-sided p-value for a passes of m against b of n."""
    k = a + b
    def p(x):
        return comb(m, x) * comb(n, k - x) / comb(m + n, k)
    seen = p(a) * (1 + 1e-9)
    return min(1.0, sum(q for q in map(p, range(max(0, k - n), min(m, k) + 1)) if q <= seen))


def runs(wording, column, series=None):
    """0/1 verdicts of a wording, in batch order: each slice of 5 is a batch."""
    return [int(r[column]) for r in sorted((r for r in ROWS if r["wording"] == wording and series in (None, r["series"])),
                                           key=lambda r: (int(r["batch"]), int(r["run"])))]


def batches(x):
    return [sum(x[i:i + 5]) for i in range(0, len(x), 5)]


def spread(groups):
    """Sum over wordings of the squared gaps between batches, in units of luck."""
    total = 0
    for x in groups:
        p = sum(x) / len(x)
        if 0 < p < 1:
            total += sum((c - 5 * p) ** 2 for c in batches(x)) / (5 * p * (1 - p))
    return total


def permutation(groups, draws=20000):
    seen = spread(groups)
    null = [spread([rng.sample(x, len(x)) for x in groups]) for _ in range(draws)]
    return seen, sum(null) / draws, sum(t >= seen - 1e-9 for t in null) / draws


def icc(groups):
    """One-way ANOVA, batches within wordings."""
    between = within = dfb = dfw = 0
    for x in groups:
        p, c = sum(x) / len(x), batches(x)
        between += sum(5 * (k / 5 - p) ** 2 for k in c)
        within += sum(k * (1 - k / 5) for k in c)
        dfb, dfw = dfb + len(c) - 1, dfw + 4 * len(c)
    b, w = between / dfb, within / dfw
    return (b - w) / (b + 4 * w)


def correlated(p, rho, n):
    """n runs in batches of 5 whose pass rate varies from batch to batch (beta law) with correlation rho."""
    a = (1 - rho) / rho if rho else None
    out = []
    for _ in range(n // 5):
        q = rng.betavariate(p * a, (1 - p) * a) if rho else p
        out += [int(rng.random() < q) for _ in range(5)]
    return out


def as_little(groups, rho, draws=20000):
    """Chance of a spread as small as the one seen, if the correlation were rho."""
    seen = spread(groups)
    return sum(spread([correlated(sum(x) / len(x), rho, len(x)) for x in groups]) <= seen + 1e-9 for _ in range(draws)) / draws


def by_delay(column, bins, draws=2000):
    """Mean likeness of two runs of one wording, by minutes between their starts; 0 = no more alike than luck."""
    groups = []
    for w in WORDINGS:
        rows = [r for r in ROWS if r["wording"] == w]
        t = [datetime.fromisoformat(r["start"]).timestamp() / 60 for r in rows]
        groups.append(([int(r[column]) for r in rows],
                       [[(i, j) for i, j in combinations(range(len(rows)), 2) if lo <= abs(t[i] - t[j]) < hi] for lo, hi in bins]))
    def likeness(values):
        out = []
        for b in range(len(bins)):
            total = n = 0
            for x, (_, pairs) in zip(values, groups):
                p = sum(x) / len(x)
                s = [(v - p) / (p * (1 - p)) ** .5 for v in x]
                total += sum(s[i] * s[j] for i, j in pairs[b])
                n += len(pairs[b])
            out.append(total / n)
        return out
    seen = likeness([x for x, _ in groups])
    null = list(zip(*(likeness([rng.sample(x, len(x)) for x, _ in groups]) for _ in range(draws))))
    for b, (lo, hi) in enumerate(bins):
        n, mean = sorted(null[b]), sum(null[b]) / draws
        print(f"  {lo:>3} to {hi:<3} min: {sum(len(g[1][b]) for g in groups):4} pairs, likeness {seen[b] - mean:+.2f}, "
              f"luck {n[draws // 40] - mean:+.2f} to {n[-draws // 40] - mean:+.2f}")


def main():
    for column in JUDGES:
        groups = [runs(w, column) for w in WORDINGS]
        print(f"\n== {column}")
        for w, x in zip(WORDINGS, groups):
            print(f"{w}: {sum(x)}/{len(x)}, by batch {batches(x)}")
        for name, g in (("all 28 batches", groups), ("16 stored", [runs(w, column, "stored") for w in WORDINGS]),
                        ("12 new", [runs(w, column, "new") for w in ("A3", "B1")])):
            print("%s: spread %.1f, luck gives %.1f, p %.2f, correlation %+.2f" % (name, *permutation(g), icc(g)))
        print("chance of so little spread, by true correlation:",
              {rho: round(as_little(groups, rho), 3) for rho in (0, .05, .1, .15, .16, .17, .2, .3)})
        for w in ("A3", "B1"):
            a, b = runs(w, column, "stored"), runs(w, column, "new")
            print(f"{w}, stored against new: {sum(a)}/{len(a)} and {sum(b)}/{len(b)}, p {fisher(sum(a), len(a), sum(b), len(b)):.2f}")
        by_delay(column, [(0, 2), (2, 5), (15, 30), (30, 60), (60, 120), (120, 260)])
    print("\nfalse alarms of the usual series, both versions followed half the time: runs added in launches of 5, in one launch of 10")
    for rho in (0, .1, .16):
        five, ten = (threshold.looks(.5, .5, threshold.chosen(), rho, batch)[0] for batch in (5, None))
        print(f"correlation {rho}: {five:.1%}, {ten:.1%}")
    reread = [r for r in ROWS if r["reread"]]
    print(f"\nstored replies read twice: {len(reread)}, same verdict {sum(r['reader'] == r['reread'] for r in reread)}")
    for r in ROWS:
        if r["reader"] != r["bench"] or r["reread"] not in ("", r["reader"]):
            print("differ:", {k: r[k] for k in ("wording", "batch", "run", "reader", "certainty", "haiku", "bench", "reread")})


main()
