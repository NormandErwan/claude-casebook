"""Claude Code as a command: its command line, a paid launch and its end."""
import os
import re
import signal
import subprocess
import sys

GRACE_S = 10  # for claude to write its partial result once told to stop
STOPPED = []  # not empty once this script was told to stop: launch nothing more


def end_group(p):
    """Kill what is left of `p`, started in its own session."""
    try:
        os.killpg(p.pid, signal.SIGKILL)
    except ProcessLookupError:  # nothing left in the group
        pass
    p.wait()


def launch(cmd, argv, output=None, kept="keeping the traces"):
    """Exit code of the paid `argv`, 130 when interrupted; its output goes to the
    file `output` if given. A tool's time limit sends SIGTERM: claude gets it too,
    then GRACE_S to finish, and its process group ends with it. The caller then
    keeps the traces: later signals no longer interrupt this script."""
    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, lambda *_: STOPPED.append(True))
    p = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=output, stderr=output,
                         start_new_session=True)
    while not STOPPED:
        try:
            return p.wait(0.2)
        except subprocess.TimeoutExpired:
            pass
    print(f"ab-test-instructions {cmd}: interrupted, {kept}", file=sys.stderr)
    p.terminate()
    try:
        p.wait(GRACE_S)
    except subprocess.TimeoutExpired:
        pass
    end_group(p)
    return 130


def eval_cmd(arm, flags, extra):
    return ["claude", "plugin", "eval", arm, *flags, "--ablation", "none",
            "--trust-plugin", "--no-publish", *extra]


def claude_version():
    """The installed Claude Code's version, None when it does not say."""
    try:
        said = subprocess.run(["claude", "--version"], capture_output=True, text=True, errors="replace", timeout=30,
                              stdin=subprocess.DEVNULL).stdout
    except (OSError, subprocess.TimeoutExpired):
        return None
    found = re.search(r"\d+\.\d+\.\d+\S*", said)
    return found[0] if found else None
