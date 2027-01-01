"""preflight: checks of the setup, then a pilot."""
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile

from ..arm import arm_name
from ..arm_copy import keep_reports, ready_arm
from ..cases import case_matches, case_names
from ..claude_md import check_requests
from ..claude_process import eval_cmd, launch
from ..errors import UsageError
from ..flags import granted, has_flag
from ..kept_traces import check_traces, keep_run, keep_unscored, new_batch, take_traces
from ..receipts import now, pilot_state, write_receipt
from ..results import read_result
from ..secret_scan import report_secrets, warn_no_scanner
from ..temp_dirs import eval_dirs, move_tmpdir, remove_kept, run_root
from ..trace_events import blocks, last_reply, read_events, summarize


def fail(msg):
    sys.exit(f"ab-test-instructions preflight: FAIL {msg}")


def ok(msg):
    print(f"ab-test-instructions preflight: ok   {msg}")


def check_sandbox(flags):
    if not any(t == "Bash" or t.startswith("Bash(") for t in granted(flags)):
        return ok("no Bash grant: sandbox not needed")
    missing = [b for b in ("bwrap", "socat") if not shutil.which(b)]
    if missing:
        fail(f"Bash granted but {', '.join(missing)} missing: plugin eval refuses Bash; "
             "install (Debian/Ubuntu): apt-get update && apt-get install -y bubblewrap socat")
    ok("Bash sandbox backends present")


def scaffold_script(yaml_text):
    """scaffold_script value: quotes stripped, trailing `# comment` dropped."""
    m = re.search(r"^\s*scaffold_script:[ \t]*(.*)$", yaml_text, re.M)
    if not m:
        return None
    v = m.group(1).strip()
    q = re.match(r"""(["'])(.*?)\1""", v)
    return q.group(2) if q else re.sub(r"\s+#.*$", "", v).strip() or None


def check_scaffolds(arm):
    n = 0
    for case_yaml in sorted(glob.glob(os.path.join(arm, "evals", "*", "case.yaml"))):
        case_dir = os.path.dirname(case_yaml)
        with open(case_yaml) as f:
            script = scaffold_script(f.read())
        if not script:
            continue
        scaffold = os.path.join(case_dir, script)
        if not os.path.isfile(scaffold):
            fail(f"{os.path.relpath(scaffold, arm)} named in case.yaml does not exist")
        with tempfile.TemporaryDirectory() as ws:
            for step in (scaffold, os.path.join(case_dir, "check.sh")):
                if not os.path.exists(step):
                    continue  # check.sh is optional
                # plugin eval gives a scaffold PATH only: a tool found through
                # another inherited var here would be missing in the run.
                r = subprocess.run(["bash", os.path.abspath(step)], cwd=ws,
                                   env={"PATH": os.environ.get("PATH", "")},
                                   capture_output=True, text=True, stdin=subprocess.DEVNULL)
                if r.returncode:
                    fail(f"{os.path.relpath(step, arm)} exit {r.returncode}: {r.stderr.strip()[-300:]}")
        n += 1
    ok(f"{n} scaffolds green")


def check_load(arm, flags):
    r = subprocess.run(eval_cmd(arm, flags, ["--max-cost-usd", "0"]),
                       capture_output=True, text=True, stdin=subprocess.DEVNULL)
    warns = [l for l in (r.stdout + r.stderr).splitlines()
             if (l.startswith(("⚠", "✗")) or "not granted" in l) and "cost ceiling $0" not in l]
    if warns:
        fail("load check:\n  " + "\n  ".join(warns[:10]))
    ok("load check: no case warning")


def launch_pilot(sent, case, flags, out):
    """(exit code, the last lines of claude) of the paid pilot, its result written in `out`."""
    with tempfile.TemporaryFile("w+", errors="replace") as output:
        rc = launch("preflight", eval_cmd(sent, flags, ["--case", case, "--runs", "1", "--keep-temp",
                                                       "--max-cost-usd", "1", "--json", out]), output)
        output.seek(0)
        return rc, "\n  ".join(output.read().strip().splitlines()[-10:])


def keep_pilot_trace(trace, batch, case):
    """Keep the trace of the pilot and print the end of its reply: (where it is, its events)."""
    copy = keep_run(trace, batch, case, "with", 0)
    if copy:
        remove_kept(run_root(trace))
    kept = copy or trace
    events = read_events(kept)
    print(f"ab-test-instructions preflight: pilot trace: {kept}\n"
          f"--- end of the pilot's reply ---\n{last_reply(events)}\n---")
    return kept, events


def check_pilot(arm, sent, case, flags, batch):
    """Launch the pilot of `case`, keep its trace whatever happens, and refuse a pilot that proves
    nothing. Returns it for its receipt."""
    out = os.path.join(batch, "pilot.json")
    before = eval_dirs()
    rc, said = launch_pilot(sent, case, flags, out)
    res = read_result(out)
    if res is None:
        keep_unscored(eval_dirs() - before, batch, "no readable result", "no-result")
        if not os.listdir(batch):
            os.rmdir(batch)
        fail(f"pilot produced no result (exit {rc}; case {case!r} exists?). claude's last lines:\n  {said}")
    print(f"ab-test-instructions preflight: pilot result: {out}")
    runs = [(c["name"], r) for c in res["cases"] for r in c["arms"].get("with", [])]
    case_name, run = runs[0] if runs else (case, {})
    first_trace = trace = run.get("tracePath")
    events = []
    if trace and os.path.exists(trace):
        trace, events = keep_pilot_trace(trace, batch, case_name)
    else:
        keep_unscored(eval_dirs() - before, batch, "the pilot's result names no trace", "not-in-result")
    if rc == 130:
        fail("pilot interrupted")
    if res.get("partial"):
        fail(f"pilot left a partial result (exit {rc}): usual cause, the $1 cap")
    if not runs:
        fail(f"pilot ran no case named {case!r}")
    if run.get("error"):
        fail(f"pilot run error: {run['error']}")
    if not events:
        fail("pilot left no readable trace")
    use = summarize(trace)
    check_session(arm, events, use, run_root(first_trace))
    print(f"ab-test-instructions preflight: pilot cost ${run['costUsd']:.4f}; skills called: {use['skills']}")
    return {"case": case_name, "trace": trace, "cost_usd": run["costUsd"],
            "claude_version": res.get("claudeVersion"), "date": now(), "failed": None}


def check_session(arm, events, use, root):
    """Refuse a pilot whose session, run under `root`, was not the arm alone with a
    working setup. `use`: its `summarize`."""
    name = arm_name(arm)
    init = next((e for e in events if e.get("subtype") == "init"), None)
    if not init:
        fail("no init event in trace")
    want = {os.path.basename(os.path.dirname(p))
            for p in glob.glob(os.path.join(arm, "skills", "*", "SKILL.md"))}
    have = {s.split(":", 1)[1] for s in init.get("skills", []) if s.startswith(name + ":")}
    if want - have:
        fail(f"arm skills missing from roster: {sorted(want - have)}")
    ok(f"{len(want)} arm skills in roster")
    # The run's own auto-memory dir sits in its temp config: not foreign.
    for key in ("memory_paths", "additional_directories"):
        val = init.get(key) or {}
        paths = val.values() if isinstance(val, dict) else val
        foreign = [p for p in paths if not str(p).startswith(root)]
        if foreign:
            fail(f"foreign context loaded ({key}): {foreign}")
    ok("no foreign memory or extra dir")

    # plugin eval scores an unwritable workspace as low scores, not as an error.
    if any(c.get("type") == "tool_result" and "Read-only file system" in str(c.get("content"))
           for e in events if e.get("type") == "user" for c in blocks(e)):
        fail("pilot hit 'Read-only file system': the run's workspace is not writable "
             f"(eval root {root}; see move_tmpdir)")
    ok("workspace writable")
    if use["denials"]:
        fail(f"permission denials: {use['denials']}")
    ok("no permission denial")
    if use["ungranted"]:
        print(f"ab-test-instructions preflight: WARN pilot called ungranted tools {sorted(set(use['ungranted']))}: "
              "grant them, or confirm the case does not need them")


def preflight(args):
    if len(args) < 2:
        raise UsageError
    arm, case, flags = args[0], args[1], args[2:]
    for bad in ("--runs", "--case", "--max-cost-usd", "--second-judge", "--deciding"):
        if has_flag(flags, bad):
            fail(f"{bad} is not a flag of preflight; pass case flags only")
    traces, flags = take_traces(flags)
    check_traces("preflight", traces, arm)
    names = [n for n in case_names(arm) if case_matches(case, n)]
    if len(names) != 1:
        fail(f"a pilot takes exactly one case, {case!r} matches {len(names)}: {', '.join(names)}")
    check_requests("preflight", arm, names)
    state = pilot_state(arm, flags)
    move_tmpdir()
    check_sandbox(flags)
    check_scaffolds(arm)
    check_load(arm, flags)
    with ready_arm("preflight", arm, names[0], flags) as sent:
        warn_no_scanner("preflight")
        batch = new_batch("preflight", traces, arm, "pilot")
        try:
            pilot = check_pilot(arm, sent, case, flags, batch)
        except (SystemExit, Exception) as e:
            write_receipt(traces, arm, state, {"case": names[0], "trace": None, "cost_usd": None,
                                               "date": now(), "failed": (str(e) or repr(e))[:500]})
            report_secrets("preflight", [batch])
            raise
        finally:
            keep_reports("preflight", arm, sent)
    write_receipt(traces, arm, state, pilot)
    report_secrets("preflight", [batch])
    print("ab-test-instructions preflight: all checks passed")
