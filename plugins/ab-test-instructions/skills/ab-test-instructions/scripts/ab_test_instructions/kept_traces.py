"""Traces: what a run leaves for reading it afterwards, and where it is kept."""
import os
import re
import shutil
import sys
import tempfile
import time

from .arm import arm_name
from .errors import die
from .flags import take_flag
from .paths import cache_dir, under
from .temp_dirs import run_root, unlock
from .trace_events import read_events

CREDENTIALS = re.compile(r"(^|[._-])(credentials?|secrets?)([._-]|$)|^\.env(\.|$)|^\.?netrc$"
                         r"|^id_(rsa|dsa|ecdsa|ed25519)|\.(pem|key|p12|env)$|^\.claude\.json|^\.envrc$"
                         r"|^\.(npmrc|pypirc)$|(^|[._-])tokens?(\.(txt|json))?$|^\.pgpass$|^service-account|^hosts\.yml$", re.I)


def take_traces(flags):
    """(traces root, flags without --traces): --traces, else $AB_TEST_INSTRUCTIONS_TRACES,
    else the user cache."""
    given, rest = take_flag(flags, "--traces")
    root = given or os.environ.get("AB_TEST_INSTRUCTIONS_TRACES") or cache_dir("claude-eval-traces")
    return os.path.abspath(os.path.expanduser(root)), rest


def git_dir(path):
    """Git dir of the repository holding `path`, shared by its worktrees; None outside one."""
    d = os.path.realpath(path)
    while True:
        g = os.path.join(d, ".git")
        if os.path.isdir(g):
            return os.path.realpath(g)
        if os.path.isfile(g):  # worktree or submodule: "gitdir: <path>"
            with open(g) as f:
                g = os.path.join(d, f.read().partition(":")[2].strip())
            common = os.path.join(g, "commondir")
            if os.path.isfile(common):
                with open(common) as f:
                    g = os.path.join(g, f.read().strip())
            return os.path.realpath(g)
        if d == os.path.dirname(d):
            return None
        d = os.path.dirname(d)


def check_traces(cmd, root, arm):
    tested = {git_dir(arm), git_dir(os.getcwd())} - {None}
    if git_dir(root) in tested or under(os.path.realpath(root), os.path.realpath(arm)):
        die(cmd, f"traces dir {root} is inside the repository of the arm or of the current directory: pass --traces DIR outside it")


def new_dir(path):
    """Create `path`, or `path`-2, -3... when taken: never an existing dir."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    n, d = 1, path
    while True:
        try:
            os.mkdir(d, 0o700)
            return d
        except FileExistsError:
            n += 1
            d = f"{path}-{n}"


def new_batch(cmd, root, arm, kind):
    """<root>/<arm>/<UTC time>-<kind>, created before the paid run needs it."""
    name = arm_name(arm)
    try:
        return new_dir(os.path.join(root, name, time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + "-" + kind))
    except OSError as e:
        die(cmd, f"cannot write traces: {e}")


def workspace(trace):
    """The run's cwd per its init event, None unless a dir of its own in the run root."""
    cwd = next((e.get("cwd") for e in read_events(trace) if e.get("subtype") == "init"), None)
    root, ws = os.path.realpath(run_root(trace)), os.path.realpath(cwd or "/")
    # A dir that also holds the trace is more than the workspace.
    if ws == root or not under(ws, root) or under(os.path.realpath(trace), ws) or not os.path.isdir(ws):
        return None
    return ws


def keep_run(trace, batch, case, arm, i):
    """Copy a run's trace and workspace under `batch`, nothing else: its temp dir
    also holds the session's config. Returns the kept trace, or None on a failure:
    the temp dir then holds the only copy."""
    omitted = []

    def skip(d, names):
        out = [n for n in names if CREDENTIALS.search(n) or not (
            os.path.islink(os.path.join(d, n)) or os.path.isfile(os.path.join(d, n))
            or os.path.isdir(os.path.join(d, n)))]
        omitted.extend(os.path.relpath(os.path.join(d, n), ws) for n in out)
        return out

    label = f"{case} {arm}-{i}"
    try:
        unlock(run_root(trace))
        slug = re.sub(r"[^\w.-]+", "-", case).lstrip(".") or "case"
        dest = new_dir(os.path.join(batch, slug, f"{arm}-{i}"))
        kept, files = os.path.join(dest, "trace.jsonl"), os.path.join(dest, "files")
        shutil.copyfile(trace, kept)
        ws = workspace(trace)
        if ws:
            shutil.copytree(ws, files, symlinks=True, ignore=skip)
            # Git never commits a path named .git, and commits the dir holding
            # one as a bare link: renamed, so a traces repository keeps the files.
            for d, dirs, names in os.walk(files):
                if ".git" in dirs + names:
                    os.rename(os.path.join(d, ".git"), os.path.join(d, "dot-git"))
                    dirs[:] = [n for n in dirs if n != ".git"]
        else:
            print(f"ab-test-instructions: {label}: no workspace found in the trace, kept the trace only",
                  file=sys.stderr)
    except Exception as e:  # any failure: the paid run's only copy must stay
        print(f"ab-test-instructions: {label}: traces not kept ({str(e)[:300]}); left in {run_root(trace)}",
              file=sys.stderr)
        return None
    if omitted:
        print(f"ab-test-instructions: {label}: {len(omitted)} workspace entries not kept "
              f"(name of a secret, or special file): {', '.join(omitted[:10])}", file=sys.stderr)
    return kept


def keep_unscored(dirs, batch, why, label):
    """Traces that no readable result lists, under `batch`/`label`. The temp dirs
    stay: another launch may be writing in one of them."""
    copies = [keep_run(t, batch, label, os.path.basename(d), 0) for d in sorted(dirs)
              for t in [os.path.join(d, "out", "trace.jsonl")] if os.path.isfile(t)]
    print(f"ab-test-instructions: WARNING {why}. {sum(map(bool, copies))} of "
          f"{len(copies)} traces kept in {batch}; temp dirs left in {tempfile.gettempdir()}", file=sys.stderr)
