"""run."""
import json
import os

from cli_testcase import Base, ONE_RUN, read, write


class RunTest(Base):
    """run: its refusals, its flags, its summary."""

    def test_run_guards(self):
        self.build("a-base")
        write(self.p("taken.json"), "")
        write(self.p("summed.runs.jsonl"), "")
        count = ("--runs", "1", "--expect-runs", "1")
        for arm, out, flags, why in (
                ("a-base", "taken.json", ("--max-cost-usd", "1"), "taken.json exists"),
                ("a-base", "summed.json", ("--max-cost-usd", "1"), "summed.runs.jsonl exists"),
                ("a-base", "free.json", (), "set --max-cost-usd"),
                ("skills", "free.json", ("--max-cost-usd", "1"), "not a plugin dir")):
            r = self.refused("run", self.p(arm), self.p(out), *flags, *count)
            self.assertIn(why, r.stderr)
        self.assertEqual(self.claude_calls(), [])

    def test_run_flags_summary_cleanup(self):
        self.build("a-base")
        self.pilot("--allow-tools", "Write", "Edit")
        out = self.p("batch/a-base.json")
        r = self.cli("run", self.p("a-base"), out, "--allow-tools", "Write", "Edit",
                    "--max-cost-usd", "2", "--runs", "1", "--expect-runs", "1", STUB_RC="3")
        self.assertEqual(r.returncode, 3, r.stderr)  # plugin eval's code
        (args,) = self.claude_calls()
        self.assertEqual((args[:2], os.path.basename(args[2])), (["plugin", "eval"], "a-base"))
        self.assertEqual(args[3:], ["--allow-tools", "Write", "Edit", "--max-cost-usd", "2",
                                    "--runs", "1", "--ablation", "none", "--keep-temp", "--trust-plugin",
                                    "--no-publish", "--json", out])
        (row,) = [json.loads(l) for l in read(self.p("batch/a-base.runs.jsonl")).splitlines()]
        self.assertEqual((row["case"], row["arm"], row["run"], row["skills"]),
                         ("c1", "with", 0, ["a:alpha"]))
        self.assertEqual(row["trace"], os.path.join(self.kept("run"), "trace.jsonl"))
        self.assertIn('"a:alpha"', read(row["trace"]))
        self.assertEqual(os.listdir(self.tmp), [], "kept temp dir not removed")

    def test_run_equals_flags(self):
        self.build("a-base")
        self.without_claude_md()
        self.ok("run", self.p("a-base"), self.p("o.json"), "--ablation=with-without",
                "--max-cost-usd=1", "--runs=2", "--expect-runs=4")
        (args,) = self.claude_calls()
        self.assertNotIn("--ablation", args)
        self.assertIn("--ablation=with-without", args)
        self.assertFalse(any("--expect-runs" in a for a in args), args)

    def three_cases(self):
        for name in ("top-one", "top-two"):
            write(self.p(f"evals/{name}/case.yaml"), f"name: {name}\n")
        self.build("a-base")

    def test_run_needs_runs_and_expected_count(self):
        self.build("a-base")
        self.assert_refused_free(self.run_arm("--expect-runs", "3"), "set --runs")
        self.assert_refused_free(self.run_arm("--runs", "3"), "set --expect-runs")
        self.assert_refused_free(self.run_arm("--runs", "x", "--expect-runs", "3"), "--runs")
        self.assert_refused_free(self.run_arm("--runs", "0", "--expect-runs", "0"), "--runs")

    def test_run_refuses_count_mismatch(self):
        self.three_cases()
        self.assert_refused_free(self.run_arm("--runs", "3", "--expect-runs", "3"),
                                 "3 cases x 3 runs x 1 arm = 9", "c1", "top-one", "top-two")
        self.assert_refused_free(self.run_arm("--runs", "3", "--expect-runs", "6", "--case", "top-*",
                                              "--ablation", "with-without"),
                                 "2 cases x 3 runs x 2 arms = 12")

    def test_run_refuses_repeated_flag(self):
        # plugin eval keeps the last value and says nothing.
        self.three_cases()
        self.assert_refused_free(self.run_arm("--runs", "3", "--expect-runs", "6", "--case", "top-one",
                                              "--case=top-two"), "--case", "'top-*'")
        self.assert_refused_free(self.run_arm("--runs", "3", "--runs", "5", "--expect-runs", "9"),
                                 "--runs given 2 times")
        self.assert_refused_free(self.run_arm("--runs", "3", "--expect-runs", "9",
                                              "--max-cost-usd", "50"), "--max-cost-usd given 2 times")

    def test_run_refuses_filter_without_match(self):
        self.three_cases()
        for glob in ("absent", "{top-one,top-two}", "TOP-*", "top"):
            self.assert_refused_free(self.run_arm("--runs", "3", "--expect-runs", "0", "--case", glob),
                                     "matches no case", "top-one")

    def test_run_refuses_what_it_cannot_count(self):
        self.build("a-base")
        count = ("--runs", "3", "--expect-runs", "3")
        self.assert_refused_free(self.run_arm(*count, "--tag", "x"), "--tag")
        self.assert_refused_free(self.run_arm(*count, "--eval-dir=other"), "--eval-dir")
        self.assert_refused_free(self.run_arm(*count, "--ablation", "all"), "--ablation")
        write(self.p("a-base/.claude-plugin/plugin.json"),
              '{"name": "a-base", "experimental": {"evals": "other"}}')
        self.assert_refused_free(self.run_arm(*count), "plugin.json", "evals")

    def test_run_reports_gap_with_result(self):
        self.build("a-base")
        self.pilot()
        r = self.run_arm("--runs", "3", "--expect-runs", "3", STUB_RUNS="2")
        self.assertNotEqual(r.returncode, 0)
        for text in ("WARNING", "expected 3 runs", "2 in", "cost cap"):
            self.assertIn(text, r.stderr)
        self.assertEqual(len(read(self.p("o.runs.jsonl")).splitlines()), 2, "partial result kept")

    def judged(self, *votes, passed=False):
        """STUB_GRADERS: one judge check per vote list, g0, g1..."""
        return json.dumps([{"name": f"g{i}", "passed": passed, "judgeVotes": v} for i, v in enumerate(votes)])

    def test_run_lists_judge_fails_split_votes_first(self):
        self.build("a-base")
        self.pilot()
        r = self.ok("run", self.p("a-base"), self.p("o.json"), *ONE_RUN,
                    STUB_GRADERS=self.judged([False] * 3, [False, True, False]))
        self.assertIn("2 FAILs from the judge", r.stdout)
        split, unanimous = r.stdout.index("FAIL PASS FAIL"), r.stdout.index("FAIL FAIL FAIL")
        self.assertLess(split, unanimous)
        row = json.loads(read(self.p("o.runs.jsonl")))
        line = r.stdout[split:].splitlines()[0]
        for part in ("c1", "with-0", "g1", row["trace"]):
            self.assertIn(part, line)
        self.assertEqual(row["judge_fails"], [{"check": "g0", "votes": [False] * 3},
                                              {"check": "g1", "votes": [False, True, False]}])

    def test_run_lists_judge_fails_of_the_no_plugin_arm(self):
        self.build("a-base")
        self.without_claude_md()
        r = self.ok("run", self.p("a-base"), self.p("o.json"), "--max-cost-usd", "1", "--runs", "1",
                    "--expect-runs", "2", "--ablation", "with-without", STUB_GRADERS=self.judged([False] * 3))
        self.assertIn("without-0", r.stdout)

    def test_run_says_when_the_judge_failed_nothing(self):
        self.build("a-base")
        self.pilot()
        script = {"name": "file", "passed": False, "explanation": "absent"}  # not the judge's
        r = self.ok("run", self.p("a-base"), self.p("o.json"), *ONE_RUN, STUB_GRADERS=json.dumps(
            [script, *json.loads(self.judged([True, False, True], passed=True))]))
        self.assertIn("no FAIL from the judge", r.stdout)

    def test_run_counts_errored_runs_beside_the_judge_fails(self):
        self.build("a-base")
        self.pilot()
        r = self.run_arm("--runs", "1", "--expect-runs", "1", STUB_ERROR="boom")
        self.assertIn("no FAIL from the judge (1 run with an error, see `compare`)", r.stdout)
