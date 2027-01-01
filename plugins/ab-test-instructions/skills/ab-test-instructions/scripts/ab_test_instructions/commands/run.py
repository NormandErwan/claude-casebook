"""run: a scored run, with fixed flags so that every arm of a batch runs alike."""
import json
import os
import sys
from dataclasses import dataclass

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


@dataclass
class Request:
    """A scored run that passed every check made before paying."""
    arm: str
    out: str
    flags: list  # for `claude plugin eval`
    picked: list  # the names of its cases
    expected: int  # agent runs
    cap: float  # dollars, the second judge included
    traces: str
    second: str  # judge named by --second-judge, None without it
    deciding: set  # "CASE/CHECK"


def read_request(args):
    """The `Request` of the command line; refuses it before anything is paid."""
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
    return Request(arm, out, flags, picked, expected, cap, traces, second, deciding)


def keep_result_traces(res, batch):
    """Copy the trace of each run of the result `res` under `batch`: ([(case, arm, index, run,
    its trace or None)], the temp dirs copied there)."""
    runs, copied = [], set()
    for c in res["cases"]:
        for arm, arm_runs in c["arms"].items():
            for i, r in enumerate(arm_runs):
                trace = r.get("tracePath")
                if trace and os.path.exists(trace):
                    copy = keep_run(trace, batch, c["name"], arm, i)
                    if copy:
                        copied.add(run_root(trace))
                    trace = copy or trace
                else:
                    trace = None
                runs.append((c["name"], arm, i, r, trace))
    return runs, copied


def summary_row(case, arm, i, r, trace, judge):
    """The row of one run in the summary. An odd trace or grader leaves it partly filled."""
    row = {"case": case, "arm": arm, "run": i, "score": r.get("score"),
           "cost_usd": r.get("costUsd"), "error": r.get("error"), "trace": trace,
           "judge": judge, "judge_fails": []}
    try:
        row["judge_fails"] = [{"check": g["name"], "votes": judge_votes(g)} for g in r.get("graders") or []
                              if not g["passed"] and judge_votes(g)]
        if trace:
            row.update(summarize(trace))
    except Exception as e:
        row["summary_error"] = repr(e)[:300]
        print(f"ab-test-instructions run: {trace} not summarised: {e!r}", file=sys.stderr)
    return row


def write_summaries(src, batch, judge="haiku"):
    """OUT.json -> OUT.runs.jsonl and the traces under `batch`, then delete the
    eval temp dirs copied there. True when each run has its trace."""
    out = summary_path(src)
    if os.path.exists(out):
        die("run", f"{out} exists")
    with open(src) as f:
        res = json.load(f)
    # Every trace is safe before any is read: one odd event must not lose the rest.
    runs, copied = keep_result_traces(res, batch)
    with open(out, "w", errors="backslashreplace") as f:
        for run_of_case in runs:
            f.write(json.dumps(summary_row(*run_of_case, judge), ensure_ascii=False) + "\n")
    removed = sum(remove_kept(d) for d in copied)
    print(f"ab-test-instructions run: {len(runs)} runs -> {out}; traces in {batch}; {removed} temp dirs removed")
    return all(trace for *_, trace in runs)


def launch_arm(request):
    """(exit code, dir of the kept traces) of the paid launch."""
    with ready_arm("run", request.arm, request.picked[0], request.flags) as sent:
        batch = new_batch("run", request.traces, request.arm, "run")
        rc = launch("run", ["claude", "plugin", "eval", sent, *request.flags, "--keep-temp", "--trust-plugin",
                            "--no-publish", "--json", request.out])
        keep_reports("run", request.arm, sent)
    return rc, batch


def keep_what_is_left(request, res, batch, before):
    """Write the summary and keep every trace of the launch, those its result `res` leaves out
    included. `before`: the eval temp dirs of other launches. True when runs are missing."""
    gap, traced = False, True
    if res is not None:
        traced = write_summaries(request.out, batch, (parse_flags(request.flags).get("--judge-model") or ["haiku"])[-1])
        gap = check_gap(request.expected, res, request.out)
    else:
        keep_unscored(eval_dirs() - before, batch, "no result file, or an unreadable one: no score", "no-result")
    left = eval_dirs() - before
    if left and (gap or not traced):
        keep_unscored(left, batch, "runs the result leaves out", "not-in-result")
    if not os.listdir(batch):
        os.rmdir(batch)
    return gap


def have_verdicts_read(request, res, stopped):
    """Note the deciding checks, then have the second judge read the verdicts, and print them."""
    out = request.out
    try:
        for check in mark_deciding(out, request.deciding):
            print(f"ab-test-instructions run: WARNING no verdict on the deciding check {check}", file=sys.stderr)
    except Exception as e:  # the paid run's result must stay usable
        print(f"ab-test-instructions run: WARNING deciding checks not noted: {e!r}. "
              f"`ab-test-instructions.py regrade {out} --max-cost-usd X --deciding CASE/CHECK`", file=sys.stderr)
    if request.second != "none":
        read_again("run", out, request.second, request.cap - (res.get("costUsd") or 0), stopped=stopped)
    print_verdicts_read("run", read_summary(out))


def run(args):
    request = read_request(args)
    out = request.out
    warn_no_scanner("run")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    move_tmpdir()
    before = eval_dirs()
    rc, batch = launch_arm(request)
    res = read_result(out)
    gap = keep_what_is_left(request, res, batch, before)
    if res is not None:
        have_verdicts_read(request, res, stopped=rc == 130)
    report_secrets("run", [batch, out, summary_path(out)])
    sys.exit(rc if res is not None and not gap else rc or 1)
