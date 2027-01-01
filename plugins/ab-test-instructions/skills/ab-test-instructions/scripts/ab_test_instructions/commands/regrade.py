"""regrade: the second judge reads the verdicts that `run` left."""
import os
import sys

from ..deciding import mark_deciding, take_deciding
from ..errors import UsageError, die
from ..flags import dollars, parse_flags, take_flag
from ..results import read_result, read_summary, summary_path, to_read
from ..second_judge import SECOND_JUDGE, print_verdicts_read, read_again
from ..temp_dirs import move_tmpdir


def regrade(args):
    if not args or args[0].startswith("-"):
        raise UsageError
    out, flags = args[0], args[1:]
    deciding, flags = take_deciding("regrade", flags)
    opts = parse_flags(flags)
    unknown = [f for f in opts if f not in ("--max-cost-usd", "--second-judge")]
    if unknown:
        die("regrade", f"unknown flag {', '.join(unknown)}")
    left = dollars("regrade", flags)
    named = take_flag(flags, "--second-judge")[0]
    judge = named or SECOND_JUDGE
    if read_result(out) is None or not os.path.exists(summary_path(out)):
        die("regrade", f"{out}: no readable result of `run`, or no {summary_path(out)} beside it")
    if not all("judge_fails" in row for row in read_summary(out)):
        die("regrade", f"{summary_path(out)} comes from an older version, which did not list the FAILs of the judge: "
                       "read them yourself, or have `grade` read them")
    others = {f["second"]["judge"] for row in read_summary(out) for f in to_read(row) if f.get("second")} - {judge}
    if others:
        die("regrade", f"{', '.join(others)} already read verdicts of {out}: keep the same second judge")
    known = {f"{c['name']}/{g.get('name')}" for c in read_result(out)["cases"] for runs in c["arms"].values()
             for r in runs for g in r.get("graders") or []}
    if deciding - known:
        die("regrade", f"--deciding {', '.join(sorted(deciding - known))}: no such check in {out}")
    mark_deciding(out, deciding)
    move_tmpdir()
    whole = read_again("regrade", out, named, left)
    print_verdicts_read("regrade", read_summary(out))
    sys.exit(0 if whole else 1)
