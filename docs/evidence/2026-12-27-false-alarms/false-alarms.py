#!/usr/bin/env python3
"""How often two identical texts show a gap. Free: stored runs and exact computation.

Usage, from the repository root: python3 docs/evidence/2026-12-27-false-alarms/false-alarms.py
"""
import collections
import json
import pathlib
import random
from math import comb

EVIDENCE = pathlib.Path(__file__).resolve().parent.parent
RATES = [i / 1000 for i in range(1001)]


def binom(n, k, p):
    return comb(n, k) * p**k * (1 - p) ** (n - k)


def chance(n_new, n_old, p, alarm):
    """Probability that alarm(passes_new, passes_old) holds when both arms pass at rate p."""
    return sum(binom(n_new, a, p) * binom(n_old, b, p)
               for a in range(n_new + 1) for b in range(n_old + 1) if alarm(a, b))


RULES = [
    ("5 against 5 runs, clear gap (4 or 5 against 0 or 1)", 5, 5, lambda a, b: a >= 4 and b <= 1),
    ("5 against 5 runs, 5 of 5 against 0 of 5", 5, 5, lambda a, b: a == 5 and b == 0),
    ("5 against 5 runs, 3 passes more or above", 5, 5, lambda a, b: a - b >= 3),
    ("5 against 5 runs, 2 passes more or above", 5, 5, lambda a, b: a - b >= 2),
    ("3 against 3 runs, 3 of 3 against 0 of 3", 3, 3, lambda a, b: a == 3 and b == 0),
    ("2 against 2 runs, 2 of 2 against 0 of 2", 2, 2, lambda a, b: a == 2 and b == 0),
    ("5 against 2 runs, 5 of 5 against 0 of 2", 5, 2, lambda a, b: a == 5 and b == 0),
    ("5 against 1 run, 5 of 5 against 0 of 1", 5, 1, lambda a, b: a == 5 and b == 0),
]


def computed():
    print("## Computed: chance of a gap in favour of one given arm, both arms identical\n")
    print("| Gap | worst case (at rate) | 50 % | 70 % | 90 % | simulated worst case |\n|---|---|---|---|---|---|")
    rng = random.Random(1)
    for name, n, m, alarm in RULES:
        worst = max(RATES, key=lambda p: chance(n, m, p, alarm))
        draws = 100_000
        hits = sum(alarm(sum(rng.random() < worst for _ in range(n)), sum(rng.random() < worst for _ in range(m)))
                   for _ in range(draws))
        cells = " | ".join(f"{chance(n, m, p, alarm):.1%}" for p in (.5, .7, .9))
        print(f"| {name} | {chance(n, m, worst, alarm):.1%} ({worst:.0%}) | {cells} | {hits / draws:.1%} |")
    print("\nIn either direction, 5 against 5 runs, at a 50 % rate:")
    for name, n, m, alarm in (RULES[0], RULES[3]):
        print(f"- {name}: {chance(n, m, .5, lambda a, b: alarm(a, b) or alarm(b, a)):.1%}")
    print("\nSix cases at a 50 % rate, at least one alarm:")
    for name, n, m, alarm in (RULES[0], RULES[3]):
        print(f"- {name}: {1 - (1 - chance(n, m, .5, alarm)) ** 6:.0%}")


def halves():
    print("\n## Stored: 60 runs, first five against last five\n")
    runs = collections.defaultdict(lambda: {"judge": True, "reader": True})
    for line in open(EVIDENCE / "2026-12-24-eval-noise" / "verdicts.jsonl"):
        row = json.loads(line)
        for who in ("judge", "reader"):
            runs[row["case"], row["run"]][who] &= row[who] == "PASS"
    print("| Case | judge | reader | judge: random halves 2 or more apart |\n|---|---|---|---|")
    for case in sorted({c for c, _ in runs}):
        ordered = [runs[k] for k in sorted(runs) if k[0] == case]
        assert len(ordered) == 10
        cells = [f"{sum(r[w] for r in ordered[:5])} and {sum(r[w] for r in ordered[5:])}" for w in ("judge", "reader")]
        total = sum(r["judge"] for r in ordered)
        apart = sum(comb(total, a) * comb(10 - total, 5 - a) for a in range(6)
                    if a <= total and 5 - a <= 10 - total and abs(2 * a - total) >= 2) / comb(10, 5)
        print(f"| `{case}` | {cells[0]} | {cells[1]} | {apart:.0%} |")


def calibration():
    print("\n## Stored: one version of a skill run twice, 15 trigger cases, 3 runs each\n")
    folder = EVIDENCE / "2026-11-16--ab-harness-calibration"
    results = []
    for name in ("calibration-b200", "backlog-200"):
        data = json.load(open(folder / f"{name}.json"))
        results.append({c["name"]: passes(c) for c in data["cases"]})
    first, second = results
    assert first.keys() == second.keys()
    gaps = collections.Counter(abs(first[c] - second[c]) for c in first)
    print("Cases by gap between the two launches:", dict(sorted(gaps.items())))
    print("Different:", {c: (first[c], second[c]) for c in first if first[c] != second[c]})
    print("Passes:", sum(first.values()), "and", sum(second.values()), "of", 3 * len(first))


def passes(case):
    return sum(r["passed"] for r in case["arms"]["with"])


if __name__ == "__main__":
    computed()
    halves()
    calibration()
