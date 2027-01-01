"""grade."""
import glob
import json
import os
import subprocess
import sys
import time

from ab_test_instructions import flags
from cli_testcase import Base, CLI, read, write


class GradeTest(Base):
    """grade: the judge reads stored replies again, with no agent to pay for."""

    def setUp(self):
        super().setUp()
        write(self.p("check.md"), '---\ntype: "llm"\n---\n\nPASS if the reply is kind.\nFAIL if not.\n')
        write(self.p("yes/a.md"), "good")
        write(self.p("yes/b.md"), "rude, split")
        write(self.p("no/a.md"), "good")
        write(self.p("no/c.txt"), "rude")

    def grade(self, *args, **env):
        return self.cli("grade", self.p("check.md"), self.p("out.json"), *args, STUB_JUDGE=self.p("arm"), **env)

    def test_grade_lists_wrong_verdicts(self):
        r = self.grade("--pass", self.p("yes"), "--fail", self.p("no"))
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = [l.strip() for l in r.stdout.splitlines()]
        self.assertIn(f"PASS  PASS PASS PASS  {self.p('yes/a.md')}", lines)
        self.assertIn(f"FAIL  FAIL PASS FAIL  {self.p('yes/b.md')}", lines)
        self.assertIn(f"FAIL  FAIL FAIL FAIL  {self.p('no/c.txt')}", lines)
        wrong = r.stdout.split("wrong", 1)[1]
        self.assertIn("2 of 4", r.stdout)
        self.assertIn("1 wrong FAIL, 1 wrong PASS", r.stdout)
        self.assertIn(self.p("yes/b.md"), wrong)
        self.assertIn(self.p("no/a.md"), wrong)
        self.assertNotIn(self.p("yes/a.md"), wrong)

    def test_grade_keeps_verdicts(self):
        self.grade("--pass", self.p("yes"), "--fail", self.p("no"), "--judge-model", "sonnet")
        res = json.loads(read(self.p("out.json")))
        self.assertEqual((res["judge"], res["cost_usd"], res["claude_version"]), ("sonnet", 0.01, "x"))
        self.assertIn("PASS if the reply is kind.", res["check"])
        self.assertEqual(res["verdicts"][1], {"reply": self.p("yes/b.md"), "expected": "PASS", "reading": 0,
                                              "verdict": "FAIL", "votes": ["FAIL", "PASS", "FAIL"]})

    def test_grade_replies_without_known_verdict(self):
        r = self.grade("--replies", self.p("yes"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(self.p("yes/a.md"), r.stdout)
        self.assertNotIn("wrong", r.stdout)

    def test_grade_launch(self):
        self.grade("--pass", self.p("yes"), "--judge-model", "sonnet", "--runs", "2")
        (args,) = self.claude_calls()
        opts = flags.parse_flags(args)
        self.assertEqual((opts["--judge-model"], opts["--runs"], opts["--ablation"]), (["sonnet"], ["2"], ["none"]))
        self.assertIn("--scaffold", args)
        self.assertEqual(len(json.loads(read(self.p("out.json")))["verdicts"]), 4)

    def test_grade_hides_expected_verdict_from_judge(self):
        # A path such as yes/a.md would tell the judge what to answer.
        self.grade("--pass", self.p("yes"), "--fail", self.p("no"))
        (d,) = glob.glob(self.p("arm/evals/*"))
        for g in glob.glob(os.path.join(d, "graders", "*.md")):
            self.assertIn("PASS if the reply is kind.\nFAIL if not.", read(g))
            self.assertNotIn(self.t, read(g))
            self.assertNotRegex(os.path.basename(g), "yes|no|pass|fail")

    def test_grade_default_judge_and_cleanup(self):
        self.grade("--pass", self.p("yes"))
        self.assertEqual(json.loads(read(self.p("out.json")))["judge"], "haiku")
        self.assertEqual([d for d in os.listdir(self.tmp) if "grade" in d], [])

    def test_grade_reports_missing_verdict(self):
        r = self.grade("--pass", self.p("yes"), STUB_MUTE="reply-001")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no verdict", r.stderr)
        self.assertIn(self.p("yes/a.md"), r.stderr)
        self.assertIn(self.p("yes/b.md"), r.stdout)

    def test_grade_reports_missing_reading(self):
        r = self.grade("--pass", self.p("yes"), "--runs", "2", STUB_RUNS="1")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no verdict", r.stderr)

    def test_grade_reports_dead_launch(self):
        r = self.grade("--pass", self.p("yes"), STUB_DIE="1")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no result", r.stderr)
        self.assertFalse(os.path.exists(self.p("out.json")))

    def test_grade_reports_run_error_beside_verdicts(self):
        r = self.grade("--pass", self.p("yes"), STUB_JUDGE_ERROR="scaffold failed")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("scaffold failed", r.stderr)
        self.assertEqual(json.loads(read(self.p("out.json")))["run_errors"], ["scaffold failed"])

    def test_grade_passes_cost_cap(self):
        self.grade("--pass", self.p("yes"), "--max-cost-usd", "0.1")
        self.assertEqual(flags.parse_flags(self.claude_calls()[0])["--max-cost-usd"], ["0.1"])

    def test_grade_interrupted_does_not_promise_traces(self):
        p = subprocess.Popen([sys.executable, CLI, "grade", self.p("check.md"), self.p("out.json"), "--pass", self.p("yes")],
                             env=dict(self.env, STUB_DIE="graceful", STUB_JUDGE=self.p("arm")),
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        for _ in range(100):
            if self.claude_calls():
                break
            time.sleep(0.1)
        time.sleep(0.5)
        p.terminate()
        _, err = p.communicate(timeout=20)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("interrupted", err)
        self.assertNotIn("keeping the traces", err)
        self.assertEqual(len(json.loads(read(self.p("out.json")))["verdicts"]), 2)

    def test_grade_refuses_before_paying(self):
        write(self.p("script.md"), "---\ntype: regex\n---\nx\n")
        write(self.p("blank.md"), "---\ntype: llm\n---\n\n")
        write(self.p("taken.json"), "{}")
        write(self.p("images/x.png"), "x")
        os.makedirs(self.p("empty"))
        yes = ("--pass", self.p("yes"))
        for check, out, flags, why in (
                ("script.md", "o.json", yes, "not read by the judge"),
                ("blank.md", "o.json", yes, "no text"),
                ("check.md", "taken.json", yes, "exists"),
                ("check.md", "o.json", (), "--pass"),
                ("check.md", "o.json", ("--pass", self.p("empty")), "no reply"),
                ("check.md", "o.json", ("--pass", self.p("absent")), "not a directory"),
                ("check.md", "o.json", ("--pass", self.p("images")), "x.png"),
                ("check.md", "o.json", (*yes, "--runs", "0"), "--runs"),
                ("check.md", "o.json", (*yes, "--modle", "x"), "--modle"),
                # An empty shell variable: half of the trial would be skipped in silence.
                ("check.md", "o.json", ("--pass", "--fail", self.p("no")), "--pass needs a folder"),
                ("check.md", "o.json", (self.p("no"), *yes), "before the first flag"),
                ("check.md", "o.json", (*yes, "--max-cost-usd"), "--max-cost-usd")):
            r = self.refused("grade", self.p(check), self.p(out), *flags)
            self.assertIn(why, r.stderr, (check, flags))
        self.assertEqual(self.claude_calls(), [])
