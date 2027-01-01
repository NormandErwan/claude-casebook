"""Starting and stopping Claude Code."""
import contextlib
import io
import os
import shutil
import signal
import subprocess
import tempfile
import threading
import time
import unittest
from unittest import mock

from ab_test_instructions import claude_process
from cli_testcase import read


class ClaudeProcessTest(unittest.TestCase):
    """Claude Code as a command."""

    def test_claude_version_survives_a_missing_or_stuck_claude(self):
        for error in (FileNotFoundError(), subprocess.TimeoutExpired("claude", 30)):
            with mock.patch.object(subprocess, "run", side_effect=error):
                self.assertIsNone(claude_process.claude_version())

    def test_launch_kills_what_ignores_sigterm(self):
        """claude and the agents it started are gone when `launch` returns."""
        for sig in (signal.SIGTERM, signal.SIGINT):
            self.addCleanup(signal.signal, sig, signal.getsignal(sig))
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        pids = os.path.join(d, "pids")
        script = f"trap '' TERM; sleep 30 & echo $$ $! > {pids}.new; mv {pids}.new {pids}; wait; sleep 30"

        def stop():
            while not os.path.exists(pids):
                time.sleep(0.02)
            os.kill(os.getpid(), signal.SIGTERM)

        threading.Thread(target=stop, daemon=True).start()
        with mock.patch.object(claude_process, "GRACE_S", 0.3), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(claude_process.launch("run", ["bash", "-c", script]), 130)
        for pid in read(pids).split():
            for _ in range(100):  # a killed orphan may wait to be reaped
                state = subprocess.run(["ps", "-o", "stat=", "-p", pid], capture_output=True, text=True).stdout
                if not state.strip() or state.startswith("Z"):
                    break
                time.sleep(0.02)
            else:
                self.fail(f"{pid} still runs")
