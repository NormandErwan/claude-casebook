"""diff: two arms must differ, and only where expected."""
import filecmp
import os
import sys

from ..errors import UsageError, die
from ..paths import under

IGNORED = (".claude-plugin/plugin.json", "evals/results")


def tree_diff(a, b, rel=""):
    """Top-most differing paths: only on one side, file vs dir, or content."""
    names = set(os.listdir(a) if os.path.isdir(a) else []) | set(os.listdir(b) if os.path.isdir(b) else [])
    for n in sorted(names):
        p, pa, pb = f"{rel}{n}", os.path.join(a, n), os.path.join(b, n)
        if not (os.path.exists(pa) and os.path.exists(pb)):
            yield p
        elif os.path.isdir(pa) and os.path.isdir(pb):
            yield from tree_diff(pa, pb, p + "/")
        elif os.path.isdir(pa) or os.path.isdir(pb) or not filecmp.cmp(pa, pb, shallow=False):
            yield p


def diff(args):
    if len(args) < 3:
        raise UsageError
    a, b, allowed = args[0].rstrip("/"), args[1].rstrip("/"), [p.rstrip("/") for p in args[2:]]
    for arm in (a, b):
        if not os.path.isdir(arm):
            die("diff", f"no dir {arm}")
    diffs = [p for p in tree_diff(a, b) if not any(under(p, i) for i in IGNORED)]
    if not diffs:
        die("diff", f"{a} and {b} are identical: the arms test nothing")
    bad = False
    for p in diffs:
        if any(under(p, x) for x in allowed):
            print(f"  expected: {p}")
        else:
            print(f"  UNEXPECTED: {p}", file=sys.stderr)
            bad = True
    if bad:
        die("diff", f"arms differ outside {' '.join(allowed)}")
    print(f"ab-test-instructions diff: differ only in: {' '.join(allowed)}")
