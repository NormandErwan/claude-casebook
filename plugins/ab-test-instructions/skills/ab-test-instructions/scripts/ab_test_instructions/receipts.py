"""Receipts: proof that this very arm had its pilot, under the same model and tools."""
import glob
import hashlib
import json
import os
import re
import sys
import time

from .arm import arm_name
from .claude_process import claude_version
from .errors import die
from .flags import parse_flags, split_tools
from .kept_traces import take_traces
from .paths import under

# Flags that change neither the arm nor how a run behaves.
LAUNCH_FLAGS = {"--case", "--runs", "--expect-runs", "--max-cost-usd", "--ablation", "--concurrency", "-j",
                "--output-dir", "--json", "--report", "--no-publish", "--publish-report", "--threshold",
                "--keep-temp", "--trust-plugin", "--verbose", "--traces"}


def pilot_state(arm, flags):
    """What a pilot vouches for: {part: value}, the arm's files and the run's setup."""
    files = {}
    for d, dirs, names in os.walk(arm):
        rel = os.path.relpath(d, arm)
        dirs[:] = [n for n in dirs if n not in ("__pycache__", ".git")
                   and os.path.normpath(os.path.join(rel, n)) != "evals/results"]
        for n in names + [n for n in dirs if os.path.islink(os.path.join(d, n))]:
            path = os.path.join(d, n)
            h = hashlib.sha256()
            if os.path.islink(path):
                h.update(b"link " + os.fsencode(os.readlink(path)) + b"\n")
            if os.path.isfile(path):
                with open(path, "rb") as f:
                    h.update(f.read())
            files[os.path.normpath(os.path.join(rel, n))] = h.hexdigest()
    opts = parse_flags(flags)
    tools = lambda name: sorted(set(split_tools(opts.pop(name, []))))
    return {"arm files": files, "model": (opts.pop("--model", None) or [None])[-1],
            "granted tools": tools("--allow-tools"), "disallowed tools": tools("--disallow-tools"),
            "scaffold": opts.pop("--scaffold", None) is not None and opts.pop("--no-scaffold", None) is None,
            "other flags": {k: v for k, v in sorted(opts.items())
                            if k not in LAUNCH_FLAGS and not re.fullmatch(r"-j\d+", k)}}


def receipts_dir(root, arm):
    return os.path.join(root, arm_name(arm), "receipts")


def state_key(state):
    return hashlib.sha256(json.dumps(state, sort_keys=True).encode()).hexdigest()


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def write_receipt(root, arm, state, pilot):
    """One receipt per arm state and case: the case's last pilot, failed or not."""
    d = receipts_dir(root, arm)
    os.makedirs(d, exist_ok=True)
    # Relative, so that a traces dir cloned elsewhere still resolves.
    if pilot["trace"] and under(pilot["trace"], root):
        pilot = {**pilot, "trace": os.path.relpath(pilot["trace"], root)}
    key = state_key({"state": state, "case": pilot["case"]})
    with open(os.path.join(d, key + ".json"), "w") as f:
        json.dump({**pilot, "state": state}, f, indent=1, sort_keys=True)


def differences(old, new):
    out = []
    for part in new:
        a, b = old.get(part), new[part]
        if a == b:
            continue
        if part == "arm files":
            names = sorted(n for n in {*(a or {}), *b} if (a or {}).get(n) != b.get(n))
            out.append(f"{part}: {', '.join(names[:5])}{f' and {len(names) - 5} more' if names[5:] else ''}")
        else:
            out.append(f"{part}: pilot {a!r}, this run {b!r}")
    return out


def read_receipts(roots, arm, state):
    """({case: its last pilot in this `state`}, [(number of differences, pilot, differences)]
    of the successful pilots in another state)."""
    last, others = {}, []
    for root in roots:
        for path in glob.glob(os.path.join(glob.escape(receipts_dir(root, arm)), "*.json")):
            try:
                with open(path) as f:
                    r = json.load(f)
                diffs = differences(r["state"], state)
                case, date, failed = r["case"], r["date"], r["failed"]
                label = f"{case}, {date}, ${r['cost_usd'] or 0:.4f}"
                trace = os.path.join(root, r["trace"] or "")
            except (OSError, ValueError, KeyError, TypeError, AttributeError):
                continue  # unreadable receipt: no proof
            if diffs:
                others += [] if failed else [(len(diffs), label, diffs)]
            elif case not in last or date > last[case]["date"]:
                last[case] = {"date": date, "failed": failed, "label": label, "trace": trace,
                              "claude_version": r.get("claude_version")}
    return last, others


def check_receipt(arm, flags, traces, picked):
    """Refuse an arm whose current state had no successful pilot, or a picked case
    whose last pilot failed; else print the pilots' traces. Looks in `traces` and
    in the default traces dir."""
    name = arm_name(arm)
    roots = list(dict.fromkeys([traces, take_traces([])[0]]))
    last, others = read_receipts(roots, arm, pilot_state(arm, flags))
    again = "run `preflight` on this arm with these case flags, and read its trace"
    for case in picked:
        if case in last and last[case]["failed"]:
            die("run", f"the last pilot of {case} failed: {last[case]['failed']}\n{again}")
    good = {case: pilot for case, pilot in last.items() if not pilot["failed"]}
    if not good and others:
        _, label, diffs = min(others)
        die("run", f"the pilot of {name} ({label}) differs from this run:\n  " + "\n  ".join(diffs) + f"\n{again}")
    if not good:
        die("run", f"no successful pilot of {name} in {' or '.join(roots)}: {again}")
    now_on = claude_version()
    for case in [c for c in good if c in picked] or good:
        pilot = good[case]
        print(f"ab-test-instructions run: pilot of {name} ({pilot['label']}): {pilot['trace']}", flush=True)
        if not os.path.exists(pilot["trace"]):
            print("ab-test-instructions run: WARNING that trace is gone from disk", file=sys.stderr)
        # Not part of the pilot's state: another version is a doubt, not a refusal.
        version = pilot["claude_version"]
        if version and now_on and version != now_on:
            print(f"ab-test-instructions run: WARNING the pilot of {case} ran on Claude Code {version}, this run on "
                  f"{now_on}: an update can change what a session loads. In doubt, run `preflight` again",
                  file=sys.stderr)
    print("ab-test-instructions run: launch only if you have read these traces: a rule other than the "
          "tested one firing there is a fixture fault to fix first", flush=True)
    bare = [c for c in picked if c not in good]
    if bare:
        print(f"ab-test-instructions run: WARNING no pilot of its own: {', '.join(bare)}", file=sys.stderr)
