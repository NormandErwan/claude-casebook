"""preflight."""
import glob
import json
import os
import shutil
import subprocess
import sys
import time
import unittest

from ab_test_instructions import flags
from ab_test_instructions.commands import preflight
from cli_testcase import Base, CLI, ONE_RUN, read, write


class PreflightTest(Base):
    def setUp(self):
        super().setUp()
        self.build("a-base")
        self.arm = self.p("a-base")
        self.reply = "\n".join(f"line {i}." for i in range(1, 21))

    def events(self, skills=("alpha", "beta"), memory="@ROOT@/memory",
               denials=(), ungranted=False, readonly=False):
        ev = [{"type": "system", "subtype": "init",
               "skills": [f"a-base:{s}" for s in skills] + ["other:x"],
               "memory_paths": {"auto": memory}, "cwd": "@ROOT@/home/cwd"}]
        if ungranted:
            ev += [{"type": "assistant", "message": {"content": [
                       {"type": "tool_use", "id": "w", "name": "WebFetch", "input": {}}]}},
                   {"type": "user", "message": {"content": [
                       {"type": "tool_result", "tool_use_id": "w",
                        "content": "No such tool available: WebFetch"}]}}]
        if readonly:
            ev.append({"type": "user", "message": {"content": [
                {"type": "tool_result", "tool_use_id": "b", "is_error": True,
                 "content": "Exit code 1\n/bin/bash: @ROOT@/tmp/cwd-1: Read-only file system"}]}})
        ev.append({"type": "result", "result": self.reply, "permission_denials": [{"tool_name": d} for d in denials]})
        path = self.p("events.jsonl")
        write(path, "".join(json.dumps(e) + "\n" for e in ev))
        return path

    def preflight(self, *flags, events=None, **env):
        return self.cli("preflight", self.arm, "c1", *flags,
                       STUB_EVENTS=events or self.events(), **env)

    def assert_fails(self, r, text):
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn(text, r.stderr)

    def test_happy_path(self):
        write(self.p("a-base/evals/c1/case.yaml"), 'name: "c1"\nscaffold_script: "setup.sh"\n')
        write(self.p("a-base/evals/c1/setup.sh"), "touch ready\n")
        write(self.p("a-base/evals/c1/check.sh"), "test -f ready\n")
        r = self.preflight("--model", "m", STUB_LOAD="⚠ cost ceiling $0: no run")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("1 scaffolds green", r.stdout)
        self.assertIn("all checks passed", r.stdout)
        load, pilot = self.claude_calls()
        self.assertIn("--max-cost-usd", load)
        self.assertEqual(pilot[pilot.index("--case") + 1], "c1")
        self.assertIn("--keep-temp", pilot)
        self.assert_pilot_kept(r)

    def test_arm_given_as_the_current_dir(self):
        r = subprocess.run([sys.executable, CLI, "preflight", ".", "c1"], cwd=self.arm, capture_output=True,
                           text=True, env=dict(self.env, STUB_EVENTS=self.events()), stdin=subprocess.DEVNULL)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def assert_pilot_kept(self, r):
        d = self.kept("pilot")
        result_json = os.path.join(os.path.dirname(os.path.dirname(d)), "pilot.json")
        self.assertEqual(json.loads(read(result_json))["claudeVersion"], "x")
        self.assertTrue(os.path.isfile(os.path.join(d, "files", "report.md")))
        self.assertIn(result_json, r.stdout)
        self.assertIn(os.path.join(d, "trace.jsonl"), r.stdout)
        self.assertEqual(os.listdir(self.tmp), [], "kept temp dir not removed")

    def test_failed_pilot_kept(self):
        r = self.preflight(events=self.events(denials=["Edit"]))
        self.assert_fails(r, "permission denials")
        self.assert_pilot_kept(r)
        self.assertIn("line 6.", r.stdout)
        self.assertNotIn("line 5.", r.stdout)

    def test_errored_pilot_kept(self):
        r = self.preflight(STUB_ERROR="timeout")
        self.assert_fails(r, "pilot run error: timeout")
        self.assert_pilot_kept(r)

    def test_pilot_reply_without_result_event(self):
        write(self.p("ev.jsonl"), json.dumps({"type": "assistant", "message": {"content": [
            {"type": "text", "text": "cut short"}]}}) + "\n")
        r = self.preflight(events=self.p("ev.jsonl"))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("cut short", r.stdout)

    def assert_unscored_pilot_kept(self, err):
        (trace,) = glob.glob(self.p("traces/a-base/*-pilot/no-result/*/trace.jsonl"))
        (receipt,) = glob.glob(self.p("traces/a-base/receipts/*.json"))
        self.assertTrue(json.loads(read(receipt))["failed"], err)

    def test_pilot_without_result_keeps_trace(self):
        r = self.preflight(STUB_DIE="1")
        self.assert_fails(r, "no result")
        self.assertIn("stub: died", r.stderr)
        self.assert_unscored_pilot_kept(r.stderr)

    def test_pilot_with_unreadable_result_keeps_trace(self):
        r = self.preflight(STUB_CUT="1")
        self.assert_fails(r, "no result")
        self.assert_unscored_pilot_kept(r.stderr)

    def test_terminated_pilot_keeps_trace(self):
        rc, err = self.terminate("preflight", self.arm, "c1", STUB_EVENTS=self.events(), STUB_DIE="wait")
        self.assertNotEqual(rc, 0)
        self.assertIn("interrupted", err)
        self.assert_unscored_pilot_kept(err)

    def assert_failed_receipt(self):
        (receipt,) = glob.glob(self.p("traces/a-base/receipts/*.json"))
        self.assertTrue(json.loads(read(receipt))["failed"])

    def test_capped_pilot_is_no_success(self):
        r = self.preflight(STUB_RUNS="1", STUB_RC="2")
        self.assert_fails(r, "partial result")
        self.assertTrue(os.path.isfile(os.path.join(self.kept("pilot"), "trace.jsonl")))
        self.assert_failed_receipt()

    def test_pilot_trace_the_result_leaves_out_is_kept(self):
        for env in ({"STUB_RUNS": "0"}, {"STUB_NO_PATH": "1"}):
            with self.subTest(env):
                shutil.rmtree(self.p("traces"), True)
                self.assertNotEqual(self.preflight(**env).returncode, 0)
                self.assertEqual(len(glob.glob(self.p("traces/a-base/*-pilot/not-in-result/*/trace.jsonl"))), 1)
                self.assert_failed_receipt()
                for d in os.listdir(self.tmp):
                    shutil.rmtree(os.path.join(self.tmp, d))

    def test_terminated_pilot_with_result_is_no_success(self):
        rc, err = self.terminate("preflight", self.arm, "c1", STUB_EVENTS=self.events(),
                                   STUB_DIE="graceful")
        self.assertNotEqual(rc, 0)
        self.assertIn("pilot interrupted", err)
        self.assert_failed_receipt()

    def test_crashed_check_writes_failed_receipt(self):
        self.assertEqual(self.preflight().returncode, 0)
        write(self.p("odd.jsonl"), read(self.events()).replace('"skills": [', '"skills": null, "x": ['))
        self.assertNotEqual(self.preflight(events=self.p("odd.jsonl")).returncode, 0)
        r = self.refused("run", self.arm, self.p("o.json"), *ONE_RUN)
        self.assertIn("last pilot of c1 failed", r.stderr)

    def test_no_pilot_leaves_no_trace_dir(self):
        self.refused("preflight", self.arm, "c1", STUB_LOAD="⚠ c1: x")
        self.assertFalse(os.path.exists(self.p("traces")))

    def test_refuses_set_flags(self):
        for bad in ("--runs", "--case", "--max-cost-usd", "--runs=3"):
            self.refused("preflight", self.arm, "c1", bad, "1")
        self.assertEqual(self.claude_calls(), [])

    def test_bash_without_sandbox(self):
        r = self.preflight("--allow-tools", "Bash", PATH=self.bin)
        self.assert_fails(r, "apt-get install -y bubblewrap socat")
        self.assertEqual(self.claude_calls(), [])

    def test_red_scaffold(self):
        write(self.p("a-base/evals/c1/case.yaml"), 'name: "c1"\nscaffold_script: "setup.sh"\n')
        write(self.p("a-base/evals/c1/setup.sh"), "echo broken >&2; exit 4\n")
        self.assert_fails(self.preflight(), "setup.sh exit 4: broken")

    def test_load_warning(self):
        self.assert_fails(self.preflight(STUB_LOAD="⚠ c1: tool Bash not granted"), "load check")

    def dry_runs(self):
        path = self.log + ".dry"
        return [json.loads(l) for l in read(path).splitlines()] if os.path.exists(path) else []

    def test_claude_md_reaches_the_agent(self):
        r = self.preflight("--model", "m")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("the agent receives the CLAUDE.md whole, before the request", r.stdout)
        rendered, _, _, check = self.dry_runs()
        self.assertEqual(rendered["args"][0], "-p")
        self.assertEqual(os.path.basename(check["args"][2]), "a-base")
        self.assertIn("m", check["args"])

    def test_delivery_check_has_no_credential(self):
        r = self.preflight(ANTHROPIC_AUTH_TOKEN="SECRET", CLAUDE_CODE_OAUTH_TOKEN="SECRET",
                           CLAUDE_CODE_USE_BEDROCK="1", HOME=self.p("home"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(len(self.dry_runs()), 4)  # the rules, the case with and without its git status, then the whole
        for check in self.dry_runs():
            self.assertNotIn("SECRET", check["env"].values())
            self.assertNotIn("CLAUDE_CODE_USE_BEDROCK", check["env"])
            self.assertTrue(check["env"]["ANTHROPIC_BASE_URL"].startswith("http://127.0.0.1:"))
            self.assertNotEqual(check["env"]["HOME"], self.p("home"))

    def test_empty_claude_md_refused(self):
        write(self.p("a-base/claude-md.txt"), "<!-- nothing -->\n")
        self.assert_fails(self.preflight(), "Claude Code loads nothing from this CLAUDE.md")
        self.assertEqual([c for c in self.claude_calls() if "--json" in c], [])  # nothing paid

    def test_report_of_the_delivery_check_not_kept(self):
        self.assertEqual(self.preflight().returncode, 0)
        self.assertFalse(os.path.exists(self.p("a-base/evals/results")))

    def test_terminated_delivery_check_leaves_nothing(self):
        p = subprocess.Popen([sys.executable, CLI, "preflight", self.arm, "c1"], stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL, env=dict(self.env, STUB_DRY_WAIT=self.p("pid")))
        for _ in range(200):
            if os.path.exists(self.p("pid")) and read(self.p("pid")):
                break
            time.sleep(0.05)
        p.terminate()
        self.assertNotEqual(p.wait(20), 0)
        with self.assertRaises(ProcessLookupError):
            os.kill(int(read(self.p("pid"))), 0)
        self.assertEqual(os.listdir(self.tmp), [])

    def test_claude_md_not_received_stops_before_paying(self):
        for how, why in (("cut", "not whole"), ("after", "after the request"), ("system", "in a system message"),
                         ("none", "sent no request")):
            with self.subTest(how):
                if os.path.exists(self.log):
                    os.remove(self.log)
                self.assert_fails(self.preflight(STUB_SENT=how), why)
                self.assertEqual([c for c in self.claude_calls() if "--json" in c], [])

    def test_no_delivery_check_without_claude_md(self):
        self.ok("build", "--out", self.p("bare"), "--evals", self.p("evals"))
        self.ok("preflight", self.p("bare"), "c1", STUB_EVENTS=self.events())
        self.assertEqual(self.dry_runs(), [])
        self.assertEqual({c[2] for c in self.claude_calls()}, {self.p("bare")})

    def test_request_that_cannot_follow_a_claude_md(self):
        for text, why in (("---\nmax_turns: 3\n---\n/deploy now\n", "starts with /"), ("---\nmax_turns: 3\n---\n", "no request"),
                          (None, "no request")):
            with self.subTest(text):
                path = self.p("a-base/evals/c1/prompt.md")
                if text is None:
                    os.remove(path)
                else:
                    write(path, text)
                self.assert_fails(self.preflight(), why)
        self.assertEqual(self.claude_calls(), [])

    def test_history_warns(self):
        write(self.p("a-base/evals/c1/case.yaml"), 'name: "c1"\ncontext:\n  history_file: turns.jsonl\n')
        r = self.preflight()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("WARNING c1 resumes a conversation", r.stderr)

    def test_import_warns(self):
        write(self.p("a-base/claude-md.txt"), "See @README.md.\n- @~/mine.md, then @docs/a.md\n")
        r = self.preflight()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("WARNING the CLAUDE.md holds @README.md, @~/mine.md, @docs/a.md: if it imports", r.stderr)

    def test_no_import_no_warning(self):
        write(self.p("a-base/claude-md.txt"), "Mail me@x.org, `@a.md`.\n<!-- @b.md -->\n```\n@c.md\n```\n")
        r = self.preflight()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("WARNING the CLAUDE.md", r.stderr)

    def test_request_also_written_in_the_claude_md(self):
        write(self.p("a-base/evals/c1/prompt.md"), "Be brief.\n")  # a rule of base.md
        self.assertEqual(self.preflight().returncode, 0)
        self.assert_fails(self.preflight(STUB_SENT="after"), "after the request")

    def test_skill_missing(self):
        self.assert_fails(self.preflight(events=self.events(skills=["alpha"])), "['beta']")

    def test_unloadable_case(self):
        self.assert_fails(self.preflight(STUB_LOAD="✗ evals/c1/case.yaml: name: Required"), "load check")

    def test_foreign_memory(self):
        r = self.preflight(events=self.events(memory="/home/someone/.claude/memory"))
        self.assert_fails(r, "foreign context loaded (memory_paths)")

    def test_permission_denial(self):
        self.assert_fails(self.preflight(events=self.events(denials=["Edit"])),
                          "permission denials: ['Edit']")

    def test_readonly_workspace(self):
        # anthropics/claude-code#104631: the run is scored, not errored.
        self.assert_fails(self.preflight(events=self.events(readonly=True)),
                          "pilot hit 'Read-only file system'")

    def test_ungranted_warns(self):
        r = self.preflight(events=self.events(ungranted=True))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("WARN pilot called ungranted tools ['WebFetch']", r.stdout)


    def test_missing_scaffold_script(self):
        write(self.p("a-base/evals/c1/case.yaml"),
              'name: "c1"\nscaffold_script: setup.sh  # builds the fixture\n')
        self.assert_fails(self.preflight(), "setup.sh named in case.yaml does not exist")
        self.assertEqual(self.claude_calls(), [])

    def test_bash_grant_by_token(self):
        # "Bash" outside an --allow-tools value is no grant: no sandbox needed.
        r = self.preflight("--allow-tools", "BashOutput", "--model", "Bash", PATH=self.bin)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("no Bash grant", r.stdout)
        r = self.preflight("--allow-tools", "Write", "Bash(git:*)", PATH=self.bin)
        self.assert_fails(r, "Bash granted")


class SetupTest(unittest.TestCase):
    """How the setup of an arm is read."""

    def test_scaffold_script_parse(self):
        cases = {'scaffold_script: setup.sh\n': "setup.sh",
                 'scaffold_script: "s p.sh"  # quoted\n': "s p.sh",
                 "scaffold_script: 'a#b.sh'\n": "a#b.sh",
                 'scaffold_script: setup.sh   # comment\n': "setup.sh",
                 'name: x\n': None}
        for text, want in cases.items():
            self.assertEqual(preflight.scaffold_script(text), want, text)

    def test_granted(self):
        self.assertEqual(flags.granted(["--model", "m", "--allow-tools", "Write", "Bash", "--runs", "3"]),
                         ["Write", "Bash"])
        self.assertEqual(flags.granted(["--allow-tools=Read,Bash(git:*)"]), ["Read", "Bash(git:*)"])
        self.assertEqual(flags.granted(["--model", "Bash"]), [])
