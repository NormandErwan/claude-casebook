"""Figures of README.md, from verdicts.csv (one row per run, 1 = the rule was followed). python3 analyse.py"""
import csv
import random
from math import comb
from pathlib import Path


def fisher(a, m, b, n):
    """Two-sided p-value for a passes of m against b of n."""
    k = a + b
    def p(x):
        return comb(m, x) * comb(n, k - x) / comb(m + n, k)
    seen = p(a) * (1 + 1e-9)
    return min(1.0, sum(q for q in map(p, range(max(0, k - n), min(m, k) + 1)) if q <= seen))


def usual(good, bad):
    """5 runs per version, stop at p < 0.01, else 15 at p < 0.05: 1 or 2 for the look that sees the gap, else 0."""
    if fisher(sum(good[:5]), 5, sum(bad[:5]), 5) < 0.01:
        return 1
    return 2 if fisher(sum(good[:15]), 15, sum(bad[:15]), 15) < 0.05 else 0


def main():
    rows = list(csv.DictReader(Path(__file__).with_name("verdicts.csv").open()))
    def runs(case, wording, column):
        return [int(r[column]) for r in rows if (r["case"], r["wording"]) == (case, wording)]
    pairs = [("first use", "A3"), ("first use", "A5"), ("next against done when", "B1"), ("next against done when", "B2")]
    rng = random.Random(20261231)
    for column in ("reader", "sonnet", "haiku", "files"):
        print(f"\n{column}")
        ps = {w: fisher(sum(runs(c, "good", column)), 20, sum(runs(c, w, column)), 20) for c, w in pairs}
        holm, top = {}, 0
        for i, w in enumerate(sorted(ps, key=ps.get)):
            top = holm[w] = max(top, min(1, ps[w] * (len(ps) - i)))
        for c, w in pairs:
            g, b = runs(c, "good", column), runs(c, w, column)
            looks = [usual(rng.choices(g, k=15), rng.choices(b, k=15)) for _ in range(50000)]
            print(f"{w}: good {sum(g)}/20, vague {sum(b)}/20, p {ps[w]:.2g}, Holm {holm[w]:.2g}; usual series redrawn: "
                  f"first look {looks.count(1) / 500:.0f} %, in all {100 - looks.count(0) / 500:.0f} %; "
                  f"batches 1 to 3 in order: look {usual(g, b)}")
    def law(n, rate):
        return [comb(n, i) * rate**i * (1 - rate)**(n - i) for i in range(n + 1)]
    print("\nusual series, exact, one comparison")
    for good in (1.0, 0.9):
        for vague in (0.5, 0.55, 0.6, 0.7, 0.8, 0.9):
            seen = sum(w * x * y * z
                       for a, w in enumerate(law(5, good)) for b, x in enumerate(law(10, good))
                       for c, y in enumerate(law(5, vague)) for d, z in enumerate(law(10, vague))
                       if fisher(a, 5, c, 5) < 0.01 or fisher(a + b, 15, c + d, 15) < 0.05)
            print(f"good version passing {good:.0%}, vague version passing {vague:.0%}: {seen:.0%}")


main()
