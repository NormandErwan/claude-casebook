"""run: a scored run, with fixed flags so that every arm of a batch runs alike."""
import json
import os
import sys

from ..arm_copy import keep_reports, ready_arm
from ..claude_md import check_requests
from ..claude_process import launch
from ..deciding import check_deciding, mark_deciding, take_deciding
from ..errors import UsageError, die
from ..flags import dollars, has_flag, parse_flags, take_flag
from ..kept_traces import check_traces, keep_run, keep_unscored, new_batch, take_traces
from ..receipts import check_receipt
from ..results import judge_votes, read_result, read_summary, summary_path
from ..run_count import check_count, check_gap
from ..second_judge import print_verdicts_read, read_again
from ..secret_scan import report_secrets, warn_no_scanner
from ..temp_dirs import eval_dirs, move_tmpdir, remove_kept, run_root
from ..trace_events import summarize


def write_summaries(src, batch, judge="haiku"):
    """OUT.json -> OUT.runs.jsonl and the traces under `batch`, then delete the
    eval temp dirs copied there. True when each run has its trace."""
    out = summary_path(src)
    if os.path.exists(out):
        die("run", f"{out} exists")
    with open(src) as f:
        res = json.load(f)
    kept, rows, graders = set(), [], []
    for c in res["cases"]:
        for arm, runs in c["arms"].items():
            for i, r in enumerate(runs):
                row = {"case": c["name"], "arm": arm, "run": i, "score": r.get("score"),
                       "cost_usd": r.get("costUsd"), "error": r.get("error"), "trace": None,
                       "judge": judge, "judge_fails": []}
                rows.append(row)
                graders.append(r.get("graders") or [])
                t = r.get("tracePath")
                if t and os.path.exists(t):
                    copy = keep_run(t, batch, c["name"], arm, i)
                    row["trace"] = copy or t
                    if copy:
                        kept.add(run_root(t))
    # Every trace is safe before any is read: one odd event must not lose the rest.
    with open(out, "w", errors="backslashreplace") as f:
        for row, checks in zip(rows, graders):
            try:
                row["judge_fails"] = [{"check": g["name"], "votes": judge_votes(g)} for g in checks
                                      if not g["passed"] and judge_votes(g)]
                if row["trace"]:
                    row.update(summarize(row["trace"]))
            except Exception as e:
                row["summary_error"] = repr(e)[:300]
                print(f"ab-test-instructions run: {row['trace']} not summarised: {e!r}", file=sys.stderr)
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    removed = sum(remove_kept(d) for d in kept)
    print(f"ab-test-instructions run: {len(rows)} runs -> {out}; traces in {batch}; {removed} temp dirs removed")
    return all(row["trace"] for row in rows)


def run(args):
    if len(args) < 2:
        raise UsageError
    arm, out = args[:2]
    traces, flags = take_traces(args[2:])
    if not os.path.isdir(os.path.join(arm, ".claude-plugin")):
        die("run", f"{arm} is not a plugin dir")
    for taken in (out, summary_path(out)):
        if os.path.lexists(taken):
            die("run", f"{taken} exists: use a new batch dir")
    if not has_flag(flags, "--max-cost-usd"):
        die("run", "set --max-cost-usd for a paid run")
    second, flags = take_flag(flags, "--second-judge")
    deciding, flags = take_deciding("run", flags)
    expected, picked, flags = check_count(arm, flags)
    check_deciding(arm, picked, deciding)
    check_requests("run", arm, picked)
    if not has_flag(flags, "--ablation"):
        flags += ["--ablation", "none"]  # arm vs arm, compared by `compare`
    cap = dollars("run", flags)
    check_traces("run", traces, arm)
    check_receipt(arm, flags, traces, picked)
    warn_no_scanner("run")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    move_tmpdir()
    before = eval_dirs()

    with ready_arm("run", arm, picked[0], flags) as sent:
        batch = new_batch("run", traces, arm, "run")
        rc = launch("run", ["claude", "plugin", "eval", sent, *flags, "--keep-temp", "--trust-plugin",
                            "--no-publish", "--json", out])
        keep_reports("run", arm, sent)
    res = read_result(out)
    gap, traced = False, True
    if res is not None:
        traced = write_summaries(out, batch, (parse_flags(flags).get("--judge-model") or ["haiku"])[-1])
        gap = check_gap(expected, res, out)
    else:
        keep_unscored(eval_dirs() - before, batch, "no result file, or an unreadable one: no score", "no-result")
    left = eval_dirs() - before
    if left and (gap or not traced):
        keep_unscored(left, batch, "runs the result leaves out", "not-in-result")
    if not os.listdir(batch):
        os.rmdir(batch)
    if res is not None:
        try:
            for check in mark_deciding(out, deciding):
                print(f"ab-test-instructions run: WARNING no verdict on the deciding check {check}", file=sys.stderr)
        except Exception as e:  # the paid run's result must stay usable
            print(f"ab-test-instructions run: WARNING deciding checks not noted: {e!r}. "
                  f"`ab-test-instructions.py regrade {out} --max-cost-usd X --deciding CASE/CHECK`", file=sys.stderr)
        if second != "none":
            read_again("run", out, second, cap - (res.get("costUsd") or 0), stopped=rc == 130)
        print_verdicts_read("run", read_summary(out))
    report_secrets("run", [batch, out, summary_path(out)])
    sys.exit(rc if res is not None and not gap else rc or 1)
