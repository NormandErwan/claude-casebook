#!/usr/bin/env python3
"""Count the passes of the series and compare the two ways.

usage: analyse.py runs.csv
"""
import csv
import sys
from math import comb, sqrt

CASES = {"short": "easy", "long": "pulls against the rule"}


def fisher(a, n, b, m):
    total, k = comb(n + m, a + b), a + b
    p = {i: comb(n, i) * comb(m, k - i) / total for i in range(max(0, k - m), min(n, k) + 1)}
    return sum(x for x in p.values() if x <= p[a] * (1 + 1e-9))


def wilson(x, n, z=1.96):
    p, d = x / n, 1 + z * z / n
    mid, half = (p + z * z / 2 / n) / d, z * sqrt(p * (1 - p) / n + z * z / 4 / n / n) / d
    return p, mid - half, mid + half


def newcombe(a, n, b, m):
    p, pl, pu = wilson(a, n)
    q, ql, qu = wilson(b, m)
    return p - q - sqrt((p - pl) ** 2 + (qu - q) ** 2), p - q + sqrt((pu - p) ** 2 + (q - ql) ** 2)


def show(label, rows):
    count = {}
    for way in ("bench", "claude-p"):
        mine = [r for r in rows if r["way"] == way and r["valid"] == "1"]
        count[way] = sum(r["logged"] == "1" for r in mine), len(mine)
    (a, n), (b, m) = count["bench"], count["claude-p"]
    low, high = newcombe(a, n, b, m)
    print(f"{label}: bench {a}/{n}, claude -p {b}/{m}, gap {a / n - b / m:+.0%} "
          f"[{low:+.1%}, {high:+.1%}], p = {fisher(a, n, b, m):.3g}")


if __name__ == "__main__":
    data = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
    for rule in ("with", "without"):
        for size, name in CASES.items():
            show(f"{rule} the rule, {name}", [r for r in data if r["rules"] == f"{size}-{rule}"])
        show(f"{rule} the rule, both cases", [r for r in data if r["rules"].endswith(f"-{rule}")])
    for way in ("bench", "claude-p"):
        mine = [r for r in data if r["way"] == way]
        print(f"{way}: {sum(r['valid'] == '0' for r in mine)} invalid, "
              f"{sum(r['opened_rules'] == '1' for r in mine)} opened CLAUDE.md, "
              f"${sum(float(r['cost_usd']) for r in mine):.3f}")
