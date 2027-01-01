"""The temp dirs of `claude plugin eval`: where it makes them, and when they may be deleted."""
import glob
import os
import shutil
import sys
import tempfile

from .paths import cache_dir, under

# macOS: /tmp and /var/tmp resolve under /private.
SANDBOX_DENIED_TMP = ("/tmp", "/var/tmp", "/dev/shm", "/private/tmp", "/private/var/tmp")


def move_tmpdir():
    """plugin eval roots each run in $TMPDIR/claude-eval-*, and its sandbox
    denies writes to /tmp, /var/tmp and /dev/shm. Under them the deny wins over
    the run's own allowWrite: every Bash write fails "Read-only file system",
    the cwd-tracking file included, so each Bash call exits 1
    (anthropics/claude-code#104631). Root runs outside them instead:
    $AB_TEST_INSTRUCTIONS_TMPDIR (taken as given), else ~/.cache/claude-eval-tmp.
    Read-denied $HOME is fine: the run's allowRead re-opens its own root."""
    cur = os.path.realpath(tempfile.gettempdir())
    if not any(under(cur, d) for d in SANDBOX_DENIED_TMP):
        return
    new = os.path.realpath(os.environ.get("AB_TEST_INSTRUCTIONS_TMPDIR") or cache_dir("claude-eval-tmp"))
    os.makedirs(new, mode=0o700, exist_ok=True)
    os.environ["TMPDIR"] = new  # inherited by `claude plugin eval`
    tempfile.tempdir = None  # gettempdir() re-reads TMPDIR; remove_kept follows
    print(f"ab-test-instructions: TMPDIR {cur} -> {new} (plugin eval sandbox denies writes under /tmp)",
          file=sys.stderr)


def eval_dirs():
    return set(glob.glob(os.path.join(glob.escape(tempfile.gettempdir()), "claude-eval-*")))


def run_root(trace):
    """<root>/out/trace.jsonl -> <root>, the run's kept temp dir."""
    return os.path.dirname(os.path.dirname(trace))


def unlock(d):
    """Make a kept eval dir readable and writable: only <tempdir>/claude-eval-*,
    never elsewhere (False)."""
    d = os.path.realpath(d)
    if (os.path.dirname(d) != os.path.realpath(tempfile.gettempdir())
            or not os.path.basename(d).startswith("claude-eval-")):
        return False

    def writable(path):  # chmod u+rwX, so a read-only tree still goes
        if not os.path.islink(path):
            os.chmod(path, os.stat(path).st_mode | (0o700 if os.path.isdir(path) else 0o600))

    writable(d)
    for root, dirs, files in os.walk(d):
        for n in dirs + files:
            writable(os.path.join(root, n))
    return True


def remove_kept(d):
    """Delete a kept eval dir; False when `unlock` refuses it."""
    if not unlock(d):
        return False
    shutil.rmtree(os.path.realpath(d), ignore_errors=True)
    return True
