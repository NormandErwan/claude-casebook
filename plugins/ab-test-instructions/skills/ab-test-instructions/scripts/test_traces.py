"""The traces a run leaves."""
import contextlib
import glob
import io
import json
import os
import shutil
import tempfile
import unittest
from unittest import mock

from ab_test_instructions import kept_traces, trace_events
from ab_test_instructions.commands import run
from cli_testcase import Base, ONE_RUN, read, write


class TracesTest(Base):
    """What `run` keeps of each run, and where."""

    def test_run_keeps_workspace_without_credentials(self):
        self.build("a-base")
        self.pilot()
        r = self.ok("run", self.p("a-base"), self.p("o.json"), *ONE_RUN)
        d = self.kept("run")
        self.assertEqual(sorted(os.listdir(d)), ["files", "trace.jsonl"])
        # A nested .git would make a traces repository commit none of the files.
        self.assertEqual(sorted(os.listdir(os.path.join(d, "files"))),
                         ["dot-git", "outside", "report.md"])
        self.assertEqual(read(os.path.join(d, "files", "report.md")), "made by the run")
        self.assertTrue(os.path.islink(os.path.join(d, "files", "outside")), "link followed")
        self.assertNotIn("KEY", r.stdout + r.stderr)

    def test_run_traces_flag(self):
        self.build("a-base")
        self.pilot()
        for i, flag in enumerate((["--traces", self.p("t0")], [f"--traces={self.p('t1')}"])):
            self.ok("run", self.p("a-base"), self.p(f"o{i}.json"), *ONE_RUN, *flag)
            self.assertTrue(os.path.isfile(os.path.join(self.kept("run", f"t{i}"), "trace.jsonl")))
        self.assertNotIn("--traces", str(self.claude_calls()))
        self.assertEqual(glob.glob(self.p("traces/a-base/*-run")), [])
        self.refused("run", self.p("a-base"), self.p("o.json"), *ONE_RUN, "--traces")

    def test_run_never_overwrites_traces(self):
        self.build("a-base")
        self.pilot()
        for i in range(3):
            self.ok("run", self.p("a-base"), self.p(f"o{i}.json"), *ONE_RUN)
        self.assertEqual(len(glob.glob(self.p("traces/a-base/*-run*/c1/with-0/trace.jsonl"))), 3)

    def test_traces_refused_in_tested_repository(self):
        self.build("a-base")
        self.pilot()
        os.makedirs(self.p(".git/worktrees/w"))
        write(self.p(".git/worktrees/w/commondir"), "../..\n")
        write(self.p("w/.git"), f"gitdir: {self.p('.git/worktrees/w')}\n")
        for inside in ("evals/t", "w/t"):  # its tree, another worktree of it
            for cmd in (("run", self.p("a-base"), self.p("o.json"), *ONE_RUN),
                        ("preflight", self.p("a-base"), "c1")):
                r = self.refused(*cmd, "--traces", self.p(inside))
                self.assertIn("inside the repository of the arm", r.stderr)
        self.assertEqual(self.claude_calls(), [])
        os.makedirs(self.p("claude-traces/.git"))  # clone of another repository
        self.ok("run", self.p("a-base"), self.p("o.json"), *ONE_RUN,
                "--traces", self.p("claude-traces"))
        self.kept("run", "claude-traces")

    def test_traces_refused_in_arm(self):
        self.build("a-base")
        self.refused("run", self.p("a-base"), self.p("o.json"), *ONE_RUN,
                     "--traces", self.p("a-base/traces"))
        self.assertEqual(self.claude_calls(), [])

    def test_unwritable_traces_refused_before_paying(self):
        self.build("a-base")
        self.pilot()
        r = self.refused("run", self.p("a-base"), self.p("o.json"), *ONE_RUN,
                         "--traces", self.p("base.md"))
        self.assertIn("cannot write traces", r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(self.claude_calls(), [])

    def test_run_without_workspace_keeps_trace(self):
        self.build("a-base")
        self.pilot()
        # No init; cwd outside the run; cwd holding the whole run dir.
        for i, cwd in enumerate((None, self.t, "@ROOT@")):
            write(self.p("ev.jsonl"), json.dumps({"subtype": "init", "cwd": cwd} if cwd else {}) + "\n")
            r = self.ok("run", self.p("a-base"), self.p(f"o{i}.json"), *ONE_RUN,
                        "--traces", self.p(f"t{i}"), STUB_EVENTS=self.p("ev.jsonl"))
            self.assertIn("no workspace found", r.stderr)
            self.assertEqual(os.listdir(self.kept("run", f"t{i}")), ["trace.jsonl"])
            self.assertEqual(os.listdir(self.tmp), [])

    def test_run_truncated_trace(self):
        self.build("a-base")
        self.pilot()
        write(self.p("ev.jsonl"), '{"subtype": "init", "cwd": "@ROOT@/home/cwd"}\n{"type": "assis')
        self.ok("run", self.p("a-base"), self.p("o.json"), *ONE_RUN,
                STUB_EVENTS=self.p("ev.jsonl"))
        self.assertIn('{"type": "assis', read(os.path.join(self.kept("run"), "trace.jsonl")))

    def test_failed_copy_leaves_temp_dir(self):
        src = tempfile.mkdtemp(prefix="claude-eval-")
        self.addCleanup(shutil.rmtree, src, True)
        trace = os.path.join(src, "out", "trace.jsonl")
        write(trace, "{}\n")
        res = self.p("o.json")
        write(res, json.dumps({"cases": [{"name": "c1", "arms": {"with": [
            {"score": 1.0, "tracePath": trace}]}}]}))
        write(self.p("blocked"), "a file where the run dir would go")
        err = io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            run.write_summaries(res, self.p("blocked"))
        (row,) = [json.loads(l) for l in read(self.p("o.runs.jsonl")).splitlines()]
        self.assertEqual((row["score"], row["trace"]), (1.0, trace))
        self.assertTrue(os.path.isfile(trace), "only copy deleted")
        self.assertIn(src, err.getvalue())

    def test_run_keeps_non_eval_dir(self):
        self.build("a-base")
        self.pilot()
        self.ok("run", self.p("a-base"), self.p("o.json"), *ONE_RUN, STUB_PREFIX="keep-")
        (kept,) = os.listdir(self.tmp)
        self.assertTrue(kept.startswith("keep-"))

    def test_run_keeps_traces_when_a_grader_is_odd(self):
        self.build("a-base")
        self.pilot()
        r = self.run_arm("--runs", "1", "--expect-runs", "1", STUB_GRADERS=json.dumps([{"name": "g0", "explanation": ["?"]}]))
        row = json.loads(read(self.p("o.runs.jsonl")))
        self.assertTrue(os.path.exists(row["trace"]))
        self.assertIn("not summarised", r.stderr)

    def test_run_without_result_keeps_traces(self):
        self.build("a-base")
        self.pilot()
        r = self.run_arm("--runs", "1", "--expect-runs", "1", STUB_DIE="1")
        self.assertEqual(r.returncode, 137, r.stderr)
        self.assertIn("no result file", r.stderr)
        self.assertNotIn("The result is kept", r.stderr)
        (trace,) = glob.glob(self.p("traces/a-base/*-run/no-result/*/trace.jsonl"))
        self.assertEqual(read(os.path.join(os.path.dirname(trace), "files/report.md")), "made by the run")

    def test_terminated_run_keeps_traces(self):
        self.build("a-base")
        self.pilot()
        rc, err = self.terminate("run", self.p("a-base"), self.p("o.json"), *ONE_RUN, STUB_DIE="wait")
        self.assertNotEqual(rc, 0)
        self.assertIn("interrupted", err)
        self.assertEqual(len(glob.glob(self.p("traces/a-base/*-run/no-result/*/trace.jsonl"))), 1, err)

    def test_terminated_run_lets_claude_write_its_result(self):
        self.build("a-base")
        self.pilot()
        rc, err = self.terminate("run", self.p("a-base"), self.p("o.json"), *ONE_RUN, STUB_DIE="graceful")
        self.assertEqual(rc, 130, err)
        self.assertEqual(json.loads(read(self.p("o.json")))["claudeVersion"], "x")
        self.assertTrue(os.path.isfile(os.path.join(self.kept("run"), "trace.jsonl")))

    def test_unreadable_result_keeps_traces(self):
        self.build("a-base")
        self.pilot()
        r = self.run_arm("--runs", "1", "--expect-runs", "1", STUB_CUT="1")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(len(glob.glob(self.p("traces/a-base/*-run/no-result/*/trace.jsonl"))), 1, r.stderr)

    def test_run_keeps_a_trace_its_result_does_not_name(self):
        self.build("a-base")
        self.pilot()
        self.run_arm("--runs", "1", "--expect-runs", "1", STUB_NO_PATH="1")
        self.assertEqual(len(glob.glob(self.p("traces/a-base/*-run/not-in-result/*/trace.jsonl"))), 1)

    def test_partial_result_keeps_the_traces_it_leaves_out(self):
        self.build("a-base")
        self.pilot()
        write(os.path.join(self.tmp, "claude-eval-older/out/trace.jsonl"), "{}\n")
        self.run_arm("--runs", "2", "--expect-runs", "2", STUB_RUNS="1", STUB_EXTRA="1")
        (d,) = os.listdir(glob.glob(self.p("traces/a-base/*-run/not-in-result"))[0])
        self.assertTrue(d.startswith("claude-eval-extra-"), d)

    def test_odd_trace_events_do_not_lose_the_run(self):
        self.build("a-base")
        self.pilot()
        for i, odd in enumerate((
                {"type": "assistant", "message": None},
                {"type": "result", "permission_denials": None},
                {"type": "user", "message": {"content": ["text"]}},
                {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash", "input": None}]}},
                {"type": "assistant", "message": {"content": [
                    {"type": "tool_use", "name": "Bash", "input": {"command": "echo \ud83d > f"}}]}})):
            write(self.p("odd.jsonl"), json.dumps(odd) + "\n")
            self.ok("run", self.p("a-base"), self.p(f"odd{i}.json"), *ONE_RUN, STUB_EVENTS=self.p("odd.jsonl"))
            (row,) = [json.loads(l) for l in read(self.p(f"odd{i}.runs.jsonl")).splitlines()]
            self.assertTrue(os.path.exists(row["trace"]))
        write(self.p("cut.jsonl"), read(self.p("pilot.jsonl"))
              + json.dumps({"type": "result", "result": "cut \ud83d"}) + "\n")
        r = self.ok("preflight", self.p("a-base"), "c1", STUB_EVENTS=self.p("cut.jsonl"))
        self.assertIn("cut ", r.stdout)

    def test_kept_files_name_what_is_left_out(self):
        self.build("a-base")
        self.pilot()
        r = self.ok("run", self.p("a-base"), self.p("o.json"), *ONE_RUN)
        self.assertIn("not kept (name of a secret, or special file): .credentials.json", r.stderr)
        for name in ("prod.env", ".envrc", ".npmrc", ".pypirc", "token.txt", "service-account.json"):
            self.assertTrue(kept_traces.CREDENTIALS.search(name), name)
        for name in ("token-file-ops", "report.md", "environment.md"):
            self.assertFalse(kept_traces.CREDENTIALS.search(name), name)

    def test_take_traces(self):
        with mock.patch.dict(os.environ, {"XDG_CACHE_HOME": "/c"}):
            os.environ.pop("AB_TEST_INSTRUCTIONS_TRACES", None)
            self.assertEqual(kept_traces.take_traces(["--model", "m"]),
                             ("/c/claude-eval-traces", ["--model", "m"]))
            os.environ["AB_TEST_INSTRUCTIONS_TRACES"] = "/e"
            self.assertEqual(kept_traces.take_traces([]), ("/e", []))
            for flags in (["--traces", "/d", "--runs", "3"], ["--runs", "3", "--traces=/d"]):
                self.assertEqual(kept_traces.take_traces(flags), ("/d", ["--runs", "3"]))
        for bad in (["--traces"], ["--traces="], ["--traces", "--runs", "3"]):
            self.assertRaises(SystemExit, kept_traces.take_traces, bad)

    def test_credential_names(self):
        for n in (".credentials.json", "credentials", ".git-credentials", ".env", ".env.local",
                  "id_rsa", "server.pem", ".netrc", ".claude.json", "client_secret.json",
                  "api_token", "github-token.txt", ".vault-token", ".pgpass"):
            self.assertTrue(kept_traces.CREDENTIALS.search(n), n)
        for n in ("report.md", "token-file-ops", "environment.md", "secretary.md", "keys.md", "tokens.css"):
            self.assertFalse(kept_traces.CREDENTIALS.search(n), n)


class SummarizeTest(unittest.TestCase):
    def test_trace(self):
        events = [
            {"type": "system", "subtype": "init", "skills": ["a:alpha"]},
            {"type": "assistant", "message": {"content": [
                {"type": "text", "text": "hi"},
                {"type": "tool_use", "id": "t1", "name": "Skill", "input": {"skill": "a:alpha"}},
                {"type": "tool_use", "id": "t2", "name": "Write", "input": {"file_path": "/w/a.md"}},
                {"type": "tool_use", "id": "t3", "name": "Bash", "input": {"command": "echo x > b.md"}},
                {"type": "tool_use", "id": "t4", "name": "Bash", "input": {"command": "ls 2>&1"}},
                {"type": "tool_use", "id": "t5", "name": "WebFetch", "input": {"url": "u"}},
            ]}},
            {"type": "user", "message": {"content": [
                {"type": "tool_result", "tool_use_id": "t5",
                 "content": "<tool_use_error>Error: No such tool available: WebFetch</tool_use_error>"},
            ]}},
            {"type": "result", "permission_denials": [{"tool_name": "Edit", "tool_input": {}}]},
        ]
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as f:
            f.write("".join(json.dumps(e) + "\n" for e in events))
        self.addCleanup(os.remove, f.name)
        s = trace_events.summarize(f.name)
        self.assertEqual(s["skills"], ["a:alpha"])
        self.assertEqual(s["tools"], ["Skill", "Write", "Bash", "Bash", "WebFetch"])
        self.assertEqual(s["files"], ["/w/a.md"])
        self.assertEqual(s["bash_writes"], ["echo x > b.md"])
        self.assertEqual(s["ungranted"], ["WebFetch"])
        self.assertEqual(s["denials"], ["Edit"])

    def test_bash_write_pattern(self):
        writes = ["a >> f", "sed -i s/a/b/ f", "x | tee f", "mv a b", "cp a b"]
        reads = ["ls 2>&1", "cat f", "grep -n x f"]
        for c in writes:
            self.assertTrue(trace_events.BASH_WRITE.search(c), c)
        for c in reads:
            self.assertFalse(trace_events.BASH_WRITE.search(c), c)
