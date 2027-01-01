"""The receipt of a pilot."""
import glob
import json
import os
import shutil

from cli_testcase import Base, ONE_RUN, read, write


class ReceiptsTest(Base):
    """The pilot that `run` asks for."""

    def test_run_refuses_arm_without_pilot(self):
        self.build("a-base")
        r = self.run_arm("--runs", "1", "--expect-runs", "1")
        self.assert_refused_free(r, "no successful pilot of a-base", "preflight", self.p("traces"))

    def test_failed_pilot_gives_no_receipt(self):
        self.build("a-base")
        self.refused("preflight", self.p("a-base"), "c1")  # the stub's trace lacks the arm's rules
        self.assert_refused_free(self.run_arm("--runs", "1", "--expect-runs", "1"), "last pilot of c1 failed")

    def test_run_prints_pilot_trace_before_launch(self):
        self.build("a-base")
        self.pilot()
        r = self.run_arm("--runs", "1", "--expect-runs", "1", STUB_RC="3")
        trace = os.path.join(self.kept("pilot"), "trace.jsonl")
        self.assertIn(trace, r.stdout)
        self.assertIn("read", r.stdout)
        self.assertLess(r.stdout.index(trace), r.stdout.index("traces in"))
        (path,) = glob.glob(self.p("traces/a-base/receipts/*.json"))
        receipt = json.loads(read(path))
        self.assertEqual((receipt["case"], receipt["cost_usd"]), ("c1", 0.01))
        self.assertIn("date", receipt)

    def test_receipt_survives_moved_traces(self):
        self.build("a-base")
        self.pilot()
        os.rename(self.p("traces"), self.p("clone"))
        r = self.run_arm("--runs", "1", "--expect-runs", "1", "--traces", self.p("clone"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(os.path.join(self.kept("pilot", "clone"), "trace.jsonl"), r.stdout)
        shutil.rmtree(os.path.dirname(os.path.dirname(self.kept("pilot", "clone"))))
        r = self.cli("run", self.p("a-base"), self.p("o2.json"), *ONE_RUN, "--traces", self.p("clone"))
        self.assertIn("trace is gone", r.stderr)

    def test_run_warns_when_claude_changed_since_the_pilot(self):
        self.build("a-base")
        self.pilot(STUB_VERSION="2.1.357")
        r = self.ok("run", self.p("a-base"), self.p("o.json"), *ONE_RUN, STUB_VERSION="2.1.358")
        self.assertIn("WARNING", r.stderr)
        self.assertIn("2.1.357", r.stderr)
        self.assertIn("2.1.358", r.stderr)

    def test_run_does_not_warn_under_the_pilot_version(self):
        self.build("a-base")
        self.pilot(STUB_VERSION="2.1.358")
        r = self.ok("run", self.p("a-base"), self.p("o.json"), *ONE_RUN, STUB_VERSION="2.1.358")
        self.assertNotIn("Claude Code", r.stderr)

    def test_run_reads_the_version_and_nothing_else(self):
        self.build("a-base")
        self.pilot(STUB_VERSION="1.0.0")
        for i, said in enumerate(("Error: no config", "Update ready\n1.0.0 (Claude Code)", "")):
            r = self.ok("run", self.p("a-base"), self.p(f"o{i}.json"), *ONE_RUN, STUB_SAID=said)
            self.assertNotIn("this run on", r.stderr, said)

    def test_receipt_without_version_still_works(self):
        self.build("a-base")
        self.pilot()
        path = glob.glob(self.p("traces/a-base/receipts/*.json"))[0]
        receipt = json.loads(read(path))
        del receipt["claude_version"]
        write(path, json.dumps(receipt))
        r = self.ok("run", self.p("a-base"), self.p("o.json"), *ONE_RUN)
        self.assertNotIn("Claude Code", r.stderr)

    def test_receipt_ignores_launch_flags(self):
        self.build("a-base")
        os.remove(self.p("a-base/claude-md.txt"))
        self.pilot("--model", "m", "--allow-tools", "Write", "Edit")
        for i, flags in enumerate((
                ("--runs", "2", "--expect-runs", "2", "--case", "c*", "-j", "4"),
                ("--runs=1", "--expect-runs=2", "--ablation", "with-without", "--concurrency=2"),
                ("--runs", "1", "--expect-runs", "1", "--output-dir", "o", "--report", "r.html",
                 "--threshold", "0.5", "--traces", self.p("elsewhere")))):
            self.ok("run", self.p("a-base"), self.p(f"o{i}.json"), "--max-cost-usd", str(i + 1), *flags,
                    "--allow-tools=Edit,Write", "--model=m")
        write(self.p("a-base/evals/results/r.json"), "{}")
        self.ok("run", self.p("a-base"), self.p("o9.json"), *ONE_RUN, "--model", "m",
                "--allow-tools", "Write", "--allow-tools", "Edit")

    def test_receipt_names_what_differs(self):
        self.build("a-base")
        flags = ("--model", "m", "--allow-tools", "Write")
        self.pilot(*flags)
        count = ("--runs", "1", "--expect-runs", "1")
        for changed, why in (
                (("--model", "n", "--allow-tools", "Write"), ("model", "'m'", "'n'")),
                (("--model", "m"), ("granted tools", "Write")),
                ((*flags, "--disallow-tools", "Agent"), ("disallowed tools", "Agent")),
                ((*flags, "--scaffold"), ("scaffold",)),
                ((*flags, "--mocks", "off"), ("other flags", "--mocks"))):
            self.assert_refused_free(self.run_arm(*count, *changed), "differs", *why)
        write(self.p("a-base/skills/alpha/SKILL.md"), "---\nname: alpha\n---\nchanged\n")
        write(self.p("a-base/skills/alpha/new.md"), "")
        os.symlink("new.md", self.p("a-base/skills/alpha/link"))
        r = self.run_arm(*count, *flags)
        self.assert_refused_free(r, "arm files", "skills/alpha/SKILL.md", "skills/alpha/new.md",
                                 "skills/alpha/link")
        self.assertNotIn("model:", r.stderr)

    def test_receipt_covers_link_target(self):
        self.build("a-base")
        os.symlink("one", self.p("a-base/skills/alpha/link"))
        self.pilot()
        os.remove(self.p("a-base/skills/alpha/link"))
        os.symlink("two", self.p("a-base/skills/alpha/link"))
        self.assert_refused_free(self.run_arm("--runs", "1", "--expect-runs", "1"), "skills/alpha/link")

    def two_cases(self):
        write(self.p("evals/c2/case.yaml"), 'schema_version: "1.0"\nname: "c2"\n')
        write(self.p("evals/c2/prompt.md"), "Drop the column.\n")
        self.build("a-base")
        self.pilot()

    def test_receipts_are_kept_per_case(self):
        self.two_cases()
        both = ("--runs", "1", "--expect-runs", "2")
        r = self.run_arm(*both)
        self.assertEqual(r.returncode, 1, r.stderr)  # the stub returns one case of the two
        self.assertIn("no pilot of its own: c2", r.stderr)
        self.ok("preflight", self.p("a-base"), "c2", STUB_EVENTS=self.p("pilot.jsonl"))
        r = self.cli("run", self.p("a-base"), self.p("o2.json"), "--max-cost-usd", "1", *both)
        for case in ("c1", "c2"):
            self.assertRegex(r.stdout, rf"pilot of a-base \({case},.*{case}/with-0/trace.jsonl")
        self.assertNotIn("no pilot of its own", r.stderr)

    def test_run_refuses_case_whose_last_pilot_failed(self):
        self.two_cases()
        env = {"STUB_EVENTS": self.p("pilot.jsonl")}
        self.refused("preflight", self.p("a-base"), "c2", STUB_ERROR="timeout", **env)
        self.assert_refused_free(self.run_arm("--runs", "1", "--expect-runs", "2"),
                                 "last pilot of c2 failed", "timeout")
        self.ok("run", self.p("a-base"), self.p("o1.json"), *ONE_RUN, "--case", "c1")
        self.ok("preflight", self.p("a-base"), "c2", **env)
        self.ok("run", self.p("a-base"), self.p("o3.json"), *ONE_RUN, "--case", "c2")

    def test_preflight_takes_one_case(self):
        self.two_cases()
        before = len(self.claude_calls())
        for case in ("c*", "none"):
            r = self.refused("preflight", self.p("a-base"), case)
            self.assertIn("exactly one case", r.stderr)
        self.assertEqual(len(self.claude_calls()), before)

    def test_receipt_ignores_bytecode(self):
        write(self.p("skills/alpha/__pycache__/a.pyc"), "1")
        self.build("a-base")
        self.assertFalse(os.path.exists(self.p("a-base/skills/alpha/__pycache__")))
        self.pilot()
        write(self.p("a-base/skills/alpha/__pycache__/a.pyc"), "2")
        self.ok("run", self.p("a-base"), self.p("o.json"), *ONE_RUN)
