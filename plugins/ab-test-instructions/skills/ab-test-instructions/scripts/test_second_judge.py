"""The second judge, in `run`, `regrade` and `compare`."""
import contextlib
import glob
import io
import json
import os
import shutil
from unittest import mock

from ab_test_instructions import claude_process, deciding, flags, judge_launch, second_judge
from cli_testcase import Base, ONE_RUN, read, write


class SecondJudgeTest(Base):
    """The FAILs of the judge, and every verdict of a deciding check, read again by a second one."""

    def setUp(self):
        super().setUp()
        self.build("a-base")
        self.pilot()

    def fails(self, *checks, reply="a good reply", passed=False):
        """Env of a launch where the judge gives each (name, focus, evidence) a FAIL, or a PASS."""
        write(self.p("run.jsonl"), "".join(json.dumps(e) + "\n" for e in (
            {"type": "system", "subtype": "init", "cwd": "@ROOT@/home/cwd"},
            {"type": "result", "result": "an earlier turn"}, {"type": "result", "result": reply})))
        return {"STUB_EVENTS": self.p("run.jsonl"), "STUB_JUDGE": self.p("arm"),
                "STUB_CHECKS": json.dumps([{"name": n, "type": "llm", "config": {"criteria": f"PASS if {n}.", "focus": focus}}
                                           for n, focus, _ in checks]),
                "STUB_GRADERS": json.dumps([{"name": n, "passed": passed, "judgeVotes": [passed] * 3, "evidence": evidence,
                                             "weight": 1, "scored": True} for n, _, evidence in checks])}

    def launch(self, env, *flags, cap="1", out="o.json"):
        return self.ok("run", self.p("a-base"), self.p(out), "--max-cost-usd", cap, "--runs", "1",
                       *(flags or ("--expect-runs", "1")), **env)

    def first_row(self, out="o"):
        return json.loads(read(self.p(f"{out}.runs.jsonl")).splitlines()[0])

    def seconds(self, out="o"):
        return [f.get("second") for f in self.first_row(out)["judge_fails"]]

    def judged_texts(self):
        return [read(p) for p in sorted(glob.glob(self.p("arm/evals/*/replies/*.md")))]

    REPLY = ("kind", "last_message", "a good reply")

    def test_run_has_a_fail_read_again(self):
        r = self.launch(self.fails(self.REPLY))
        self.assertIn("FAIL FAIL FAIL -> PASS PASS PASS", r.stdout)
        self.assertIn("1 overturned by claude-sonnet-5-6", r.stdout)
        (fail,) = self.first_row()["judge_fails"]
        self.assertEqual(fail["votes"], [False] * 3)
        self.assertEqual(fail["second"], {"judge": "claude-sonnet-5-6", "passed": True, "votes": [True] * 3})
        self.assertFalse(json.loads(read(self.p("o.json")))["cases"][0]["arms"]["with"][0]["graders"][0]["passed"])
        self.assertEqual(self.judged_texts(), ["a good reply"])
        (grader,) = glob.glob(self.p("arm/evals/*/graders/*.md"))
        self.assertIn("PASS if kind.", read(grader))

    def test_second_launch_uses_the_second_judge_within_the_cap(self):
        self.pilot("--judge-model", "claude-haiku-5-5")
        self.launch(self.fails(self.REPLY), "--expect-runs", "1", "--judge-model", "claude-haiku-5-5")
        first, second = [c for c in self.claude_calls() if "--json" in c]
        self.assertEqual(flags.parse_flags(first)["--judge-model"], ["claude-haiku-5-5"])
        opts = flags.parse_flags(second)
        self.assertEqual((opts["--judge-model"], opts["--max-cost-usd"]), (["claude-sonnet-5-6"], ["0.9900"]))

    def test_another_second_judge(self):
        self.launch(self.fails(self.REPLY), "--expect-runs", "1", "--second-judge", "claude-opus-5-6")
        self.assertEqual(self.seconds()[0]["judge"], "claude-opus-5-6")
        self.assertFalse(any("--second-judge" in c for c in self.claude_calls()))

    def test_no_second_judge(self):
        r = self.launch(self.fails(self.REPLY), "--expect-runs", "1", "--second-judge", "none")
        self.assertEqual(self.seconds(), [None])
        self.assertIn("1 not read again", r.stdout)
        self.assertEqual(len([c for c in self.claude_calls() if "--json" in c]), 1)

    def test_a_pass_is_not_read_again(self):
        self.launch(self.fails(self.REPLY, passed=True))
        self.assertEqual(len([c for c in self.claude_calls() if "--json" in c]), 1)

    def test_file_named_by_the_focus_is_read(self):
        focus = {"source": "file", "path": "report.md"}
        r = self.launch(self.fails(("made", focus, "made by the run")))
        self.assertEqual(self.judged_texts(), ["made by the run"])
        self.assertIn("0 overturned", r.stdout)
        self.assertFalse(self.seconds()[0]["passed"])

    def test_checks_and_arms_share_one_launch(self):
        self.without_claude_md()
        self.launch(self.fails(self.REPLY, ("made", {"source": "file", "path": "report.md"}, "made by the run")),
                    "--expect-runs", "2", "--ablation", "with-without")
        self.assertEqual(len([c for c in self.claude_calls() if "--json" in c]), 2)
        rows = [json.loads(l) for l in read(self.p("o.runs.jsonl")).splitlines()]
        self.assertEqual([[f["second"]["passed"] for f in row["judge_fails"]] for row in rows], [[True, False]] * 2)

    def test_reply_that_cannot_be_read_again_is_said(self):
        for focus, evidence, why in (("last_message", "another text", "not the text the judge read"),
                                     ("last_message", "a good", "not the text the judge read"),
                                     ({"source": "file", "path": "gone.md"}, "", "gone.md is not in the kept files"),
                                     # A link the agent made must not send a file of the machine to the judge.
                                     ({"source": "file", "path": "outside"}, "", "outside is not in the kept files"),
                                     ({"source": "file", "path": "../trace.jsonl"}, "", "is not in the kept files"),
                                     ("tool_calls", "", "tool_calls")):
            with self.subTest(focus=focus):
                r = self.launch(self.fails(("kind", focus, evidence)), out="x.json")
                self.assertIn(why, r.stderr)
                self.assertIn("1 not read again", r.stdout)
                self.assertEqual(self.seconds("x"), [None])
                self.assertFalse(os.path.exists(self.p("arm")))
                os.remove(self.p("x.json"))
                os.remove(self.p("x.runs.jsonl"))

    def test_too_little_budget_left_launches_nothing(self):
        r = self.launch(self.fails(self.REPLY), cap="0.015")
        self.assertIn("regrade", r.stderr)
        self.assertEqual(self.seconds(), [None])
        self.assertEqual(len([c for c in self.claude_calls() if "--json" in c]), 1)

    def test_verdicts_of_a_failed_launch_are_not_kept(self):
        for env in ({"STUB_JUDGE_ERROR": "scaffold failed"}, {"STUB_MUTE": "reply-001"}):
            with self.subTest(env=env):
                r = self.launch({**self.fails(self.REPLY), **env}, out="x.json")
                self.assertIn("no verdict", r.stderr)
                self.assertEqual(self.seconds("x"), [None])
                shutil.rmtree(self.p("arm"))
                os.remove(self.p("x.json"))
                os.remove(self.p("x.runs.jsonl"))

    def test_budget_grows_with_the_text_and_the_price_of_the_judge(self):
        for reply, judge, cap, launches in (("good " * 100, "claude-sonnet-5-6", "0.03", 2), ("good " * 100, "claude-opus-5-6", "0.025", 1),
                                            ("good " * 10_000, "claude-sonnet-5-6", "0.15", 1)):
            with self.subTest(judge=judge, length=len(reply)):
                if os.path.exists(self.log):
                    os.remove(self.log)
                self.launch(self.fails(("kind", "last_message", reply[:300]), reply=reply), "--expect-runs", "1", "--second-judge", judge, cap=cap, out="x.json")
                self.assertEqual(len([c for c in self.claude_calls() if "--json" in c]), launches)
                os.remove(self.p("x.json"))
                os.remove(self.p("x.runs.jsonl"))

    def test_a_judge_does_not_read_its_own_fails_again(self):
        # Its FAILs alone would get a second chance: the scores would rise by luck.
        for judge in ("sonnet", "claude-sonnet-5-6", "claude-opus-5-6"):  # nor does a weaker one overrule it
            with self.subTest(judge=judge):
                self.pilot("--judge-model", judge)
                r = self.launch(self.fails(self.REPLY), "--expect-runs", "1", "--judge-model", judge, out=f"{judge}.json")
                self.assertIn("not Haiku", r.stderr)
                self.assertEqual(self.seconds(judge), [None])
                self.assertIn("not Haiku", self.refused("regrade", self.p(f"{judge}.json"), "--max-cost-usd", "1").stderr)
                self.assertIn("read by the same judge", self.refused("regrade", self.p(f"{judge}.json"), "--max-cost-usd", "1",
                                                                     "--second-judge", judge).stderr)
        self.assertFalse(os.path.exists(self.p("arm")))

    def test_a_second_judge_named_reads_the_fails_of_any_first_judge(self):
        self.pilot("--judge-model", "sonnet")
        self.launch(self.fails(self.REPLY), "--expect-runs", "1", "--judge-model", "sonnet", "--second-judge", "claude-opus-5-6")
        self.assertTrue(self.seconds()[0]["passed"])

    def test_an_interrupted_claude_stops_the_second_launch(self):
        r = self.cli("run", self.p("a-base"), self.p("o.json"), *ONE_RUN, STUB_RC="130", **self.fails(self.REPLY))
        self.assertIn("interrupted", r.stderr)
        self.assertEqual(self.seconds(), [None])

    def test_fails_of_a_trace_that_cannot_be_summarised_are_read_again(self):
        env = self.fails(self.REPLY)
        write(self.p("run.jsonl"), read(self.p("run.jsonl")) + json.dumps({"type": "result", "result": "a good reply", "permission_denials": 5}) + "\n")
        r = self.launch(env)
        self.assertIn("not summarised", r.stderr)
        self.assertTrue(self.seconds()[0]["passed"])

    def test_regrade_refuses_a_summary_of_an_older_version(self):
        self.launch(self.fails(self.REPLY))
        row = self.first_row()
        del row["judge_fails"]
        write(self.p("o.runs.jsonl"), json.dumps(row) + "\n")
        self.assertIn("older version", self.refused("regrade", self.p("o.json"), "--max-cost-usd", "1").stderr)

    def test_cost_of_a_second_launch_without_verdict_is_counted(self):
        for name in ("old", "new"):
            self.launch({**self.fails(self.REPLY), "STUB_MUTE": "reply-001"}, out=f"{name}.json")
        self.ok("compare", self.p("cmp.md"), self.p("old.json"), self.p("new.json"))
        rows = [[c.strip() for c in l.split("|")[1:-1]] for l in read(self.p("cmp.md")).split("| Arm |")[1].splitlines()]
        self.assertEqual({c[0]: c[5] for c in rows if c and c[0] in ("old", "new")}, {"old": "0.02", "new": "0.02"})

    def test_a_stop_between_the_two_launches_stops_the_second(self):
        self.launch(self.fails(self.REPLY), cap="0.012")
        with mock.patch.object(claude_process, "STOPPED", [True]), mock.patch.object(judge_launch, "launch") as launch, \
                contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertFalse(second_judge.read_again("run", self.p("o.json"), "claude-sonnet-5-6", 1))
        launch.assert_not_called()
        self.assertIn("interrupted", err.getvalue())

    def test_the_command_to_go_on_keeps_the_second_judge(self):
        r = self.launch(self.fails(self.REPLY), "--expect-runs", "1", "--second-judge", "claude-opus-5-6", cap="0.012")
        self.assertIn("--second-judge claude-opus-5-6", r.stderr)

    def test_windows_line_endings_are_read_as_they_are(self):
        self.launch({**self.fails(("made", {"source": "file", "path": "windows.md"}, "made\r\nby the run")), "STUB_WINDOWS": "1"})
        (copy,) = glob.glob(self.p("arm/evals/*/replies/*.md"))
        with open(copy, "rb") as f:
            self.assertEqual(f.read(), b"made\r\nby the run")

    def test_regrade_reads_what_run_left(self):
        env = self.fails(self.REPLY)
        self.launch(env, cap="0.015")
        r = self.ok("regrade", self.p("o.json"), "--max-cost-usd", "1", **env)
        self.assertIn("1 overturned", r.stdout)
        self.assertTrue(self.seconds()[0]["passed"])
        calls = len(self.claude_calls())
        self.ok("regrade", self.p("o.json"), "--max-cost-usd", "1", **env)  # nothing left to pay for
        self.assertEqual(len(self.claude_calls()), calls)

    def test_regrade_fails_when_a_fail_is_left(self):
        env = self.fails(("kind", "last_message", "another text"))
        self.launch(env)
        self.refused("regrade", self.p("o.json"), "--max-cost-usd", "1", **env)

    def test_regrade_refuses(self):
        self.launch(self.fails(self.REPLY))
        for args, why in (((self.p("o.json"),), "--max-cost-usd"), ((self.p("gone.json"), "--max-cost-usd", "1"), "gone.json"),
                          ((self.p("o.json"), "--max-cost-usd", "x"), "number"),
                          ((self.p("o.json"), "--max-cost-usd", "1", "--runs", "2"), "--runs"),
                          ((self.p("o.json"), "--max-cost-usd", "1", "--second-judge", "claude-opus-5-6"), "claude-sonnet-5-6")):
            self.assertIn(why, self.refused("regrade", *args).stderr)

    def test_run_refuses_an_unreadable_cap_before_paying(self):
        r = self.refused("run", self.p("a-base"), self.p("o.json"), "--max-cost-usd", "1$", "--runs", "1", "--expect-runs", "1")
        self.assertIn("number", r.stderr)
        self.assertFalse(any("--json" in c for c in self.claude_calls()))

    def test_compare_counts_the_second_verdict(self):
        made = ("made", {"source": "file", "path": "report.md"}, "made by the run")
        self.launch(self.fails(self.REPLY, made), out="new.json")
        self.launch(self.fails(self.REPLY, made, reply="a good reply", passed=True), out="old.json")
        r = self.ok("compare", self.p("cmp.md"), self.p("old.json"), self.p("new.json"))
        table = read(self.p("cmp.md"))
        self.assertIn("| c1 | kind | 1/1 | 1/1 |", table)
        self.assertIn("| c1 | made | 1/1 | 0/1 |", table)
        rows = {l.split("|")[1].strip(): [c.strip() for c in l.split("|")[1:-1]] for l in table.splitlines() if l.startswith("|")}
        overturned = rows["Arm"].index("FAILs overturned")
        self.assertEqual((rows["new"][overturned], rows["old"][overturned]), ("1/2", "0/0"))
        self.assertEqual(rows["new"][rows["Arm"].index("Mean score")], "0.50")
        self.assertEqual(rows["new"][rows["Arm"].index("Cost (USD)")], "0.02")
        self.assertNotIn("not read again", r.stderr)

    def test_compare_warns_of_fails_not_read_again(self):
        self.launch(self.fails(self.REPLY), out="old.json")
        self.launch(self.fails(self.REPLY), "--expect-runs", "1", "--second-judge", "none", out="new.json")
        r = self.ok("compare", self.p("cmp.md"), self.p("old.json"), self.p("new.json"))
        self.assertIn("not read again", r.stderr)
        self.assertIn("new: 1", r.stderr)
        self.assertNotIn("old: 1", r.stderr)
        self.assertIn("not read again", read(self.p("cmp.md")))

    def test_compare_warns_when_second_judges_differ(self):
        self.launch(self.fails(self.REPLY), out="old.json")
        self.launch(self.fails(self.REPLY), "--expect-runs", "1", "--second-judge", "claude-opus-5-6", out="new.json")
        r = self.ok("compare", self.p("cmp.md"), self.p("old.json"), self.p("new.json"))
        self.assertIn("second judges differ", r.stderr)

    # The deciding checks: every verdict read again, the PASSes too.

    DECIDING = ("--expect-runs", "1", "--deciding", "c1/kind")

    def deciding_case(self):
        """The arm's case c1 gets the checks `kind` and `made`, then a new pilot."""
        for name in ("kind", "made"):
            write(self.p(f"evals/c1/graders/{name}.md"), f"---\ntype: llm\n---\nPASS if {name}.\n")
        shutil.rmtree(self.p("a-base"))
        self.build("a-base")
        self.pilot()

    def passes(self, out="o"):
        return self.first_row(out).get("judge_passes")

    def table(self):
        rows = {l.split("|")[1].strip(): [c.strip() for c in l.split("|")[1:-1]]
                for l in read(self.p("cmp.md")).splitlines() if l.startswith("|")}
        return lambda arm, column: rows[arm][rows["Arm"].index(column)]

    def test_a_pass_of_a_deciding_check_is_read_again(self):
        self.deciding_case()
        made = ("made", "last_message", "a bad reply")
        r = self.launch(self.fails(("kind", "last_message", "a bad reply"), made, reply="a bad reply", passed=True), *self.DECIDING)
        (kind,) = self.passes()  # and not `made`, which does not decide
        self.assertEqual((kind["check"], kind["votes"]), ("kind", [True] * 3))
        self.assertEqual(kind["second"], {"judge": "claude-sonnet-5-6", "passed": False, "votes": [False] * 3})
        self.assertEqual(self.judged_texts(), ["a bad reply"])
        self.assertIn("1 PASS from the judge on the deciding checks: 1 overturned by claude-sonnet-5-6", r.stdout)
        self.assertIn("PASS PASS PASS -> FAIL FAIL FAIL", r.stdout)

    def test_a_confirmed_pass_is_counted_not_listed(self):
        self.deciding_case()
        r = self.launch(self.fails(self.REPLY, passed=True), *self.DECIDING)
        self.assertTrue(self.passes()[0]["second"]["passed"])
        self.assertIn("1 PASS from the judge on the deciding checks: 0 overturned", r.stdout)
        self.assertNotIn("PASS PASS PASS", r.stdout)

    def test_fails_and_deciding_passes_share_one_launch_in_every_arm(self):
        self.deciding_case()
        self.without_claude_md()
        env = self.fails(self.REPLY, ("made", "last_message", "a good reply"))
        graders = json.loads(env["STUB_GRADERS"])
        graders[0].update(passed=True, judgeVotes=[True] * 3)
        self.launch({**env, "STUB_GRADERS": json.dumps(graders)}, "--expect-runs", "2", "--ablation", "with-without",
                    "--deciding", "c1/kind")
        self.assertEqual(len([c for c in self.claude_calls() if "--json" in c]), 2)
        rows = [json.loads(l) for l in read(self.p("o.runs.jsonl")).splitlines()]
        self.assertEqual([[len(r["judge_fails"]), len(r["judge_passes"])] for r in rows], [[1, 1]] * 2)
        self.assertTrue(all(v["second"]["passed"] for r in rows for v in r["judge_fails"] + r["judge_passes"]))

    def test_the_budget_counts_the_deciding_passes(self):
        self.deciding_case()
        env = self.fails(self.REPLY, ("made", "last_message", "a good reply"), passed=True)
        # $0.013 left: enough for one verdict, not for two.
        r = self.launch(env, "--expect-runs", "1", "--deciding", "c1/kind", "--deciding", "c1/made", cap="0.023")
        self.assertIn("2 to read", r.stderr)
        self.assertIn("2 not read again", r.stdout)
        self.launch(env, *self.DECIDING, cap="0.023", out="one.json")
        self.assertTrue(self.passes("one")[0]["second"])

    def test_deciding_is_not_passed_to_claude(self):
        self.deciding_case()
        self.launch(self.fails(self.REPLY, passed=True), "--expect-runs", "1", "--deciding=c1/kind")
        self.assertEqual(len(self.passes()), 1)
        self.assertFalse(any("--deciding" in x for c in self.claude_calls() for x in c))

    def test_run_refuses_an_unknown_deciding_check_before_paying(self):
        self.deciding_case()
        for given, why in ((("--deciding", "c1/kid"), "c1/kid"), (("--deciding", "c2/kind"), "c2/kind"),
                           (("--deciding", "kind"), "CASE/CHECK"), (("--deciding",), "CASE/CHECK"),
                           (("--deciding", "--deciding", "c1/kind"), "CASE/CHECK"),
                           (("--deciding", "c1/kind", "c1/kid"), "c1/kid")):
            with self.subTest(given=given):
                r = self.refused("run", self.p("a-base"), self.p("o.json"), *ONE_RUN, *given)
                self.assertIn(why, r.stderr)
        self.assertFalse(any("--json" in c for c in self.claude_calls()))

    def test_a_deciding_check_may_be_named_in_its_own_text(self):
        write(self.p("evals/c1/graders/file.md"), "---\ntype: llm\nname: 'kind'\n---\nPASS if kind.\n")
        shutil.rmtree(self.p("a-base"))
        self.build("a-base")
        self.pilot()
        self.launch(self.fails(self.REPLY, passed=True), *self.DECIDING)
        self.assertEqual(len(self.passes()), 1)

    def test_a_deciding_check_may_be_written_in_the_case_file(self):
        write(self.p("evals/c1/case.yaml"), 'schema_version: "1.0"\nname: "c1"\ngraders:\n'
              '  - type: llm\n    name: "kind"  # decides\n    criteria: PASS if kind.\n  - name: made\n    type: llm\n')
        shutil.rmtree(self.p("a-base"))
        self.build("a-base")
        self.pilot()
        self.launch(self.fails(self.REPLY, passed=True), *self.DECIDING)
        self.assertEqual(len(self.passes()), 1)
        r = self.refused("run", self.p("a-base"), self.p("x.json"), *ONE_RUN, "--deciding", "c1/kid")
        self.assertIn("c1/kid", r.stderr)

    def test_any_way_to_write_a_check_is_accepted(self):
        head = 'schema_version: "1.0"\nname: "c1"\n'
        for name, case, grader in (("kind", head + "graders:\n  - {type: llm, name: kind, criteria: x}\n", ""),
                                   ("kind", head + 'graders: [{"name": "kind", "type": "llm"}]\n', ""),
                                   ("kind", head + 'graders:\n  - "name": kind\n    type: llm\n', ""),
                                   ("kind", head + "graders:\n  - name: made\n# this one decides\n  - name: kind\n", ""),
                                   ("kind", head + '"graders":\n- name: kind\n', ""),
                                   ("long name", head + "graders:\n  - name: long\n      name\n", ""),
                                   ("a/b", head, "name: a/b\n"), ("it's", head, "name: 'it''s'\n"),
                                   ("long name", head, "name: >-\n  long name\n")):
            with self.subTest(case=case, grader=grader):
                write(self.p("arm/evals/c1/case.yaml"), case)
                write(self.p("arm/evals/c1/graders/file.md"), f"---\ntype: llm\n{grader}---\nPASS.\n")
                deciding.check_deciding(self.p("arm"), ["c1"], {f"c1/{name}"})
                for wrong in ("other", "name", "llm"):
                    with self.assertRaises(SystemExit, msg=wrong):
                        deciding.check_deciding(self.p("arm"), ["c1"], {f"c1/{wrong}"})
                with self.assertRaises(SystemExit):  # a case of the arm that this launch leaves out
                    deciding.check_deciding(self.p("arm"), ["c2"], {f"c1/{name}"})

    def test_a_check_name_may_hold_a_slash(self):
        write(self.p("evals/c1/graders/file.md"), "---\ntype: llm\nname: a/b\n---\nPASS.\n")
        shutil.rmtree(self.p("a-base"))
        self.build("a-base")
        self.pilot()
        self.launch(self.fails(("a/b", "last_message", "a good reply"), passed=True), "--expect-runs", "1", "--deciding", "c1/a/b")
        self.assertTrue(self.passes()[0]["second"]["passed"])

    def test_an_odd_check_entry_does_not_lose_the_second_reading(self):
        self.deciding_case()
        env = self.fails(("made", "last_message", "a good reply"))
        for odd in ({"name": "kind", "passed": True, "explanation": ["?"]}, {"name": "kind"}, {}):
            with self.subTest(odd=odd):
                graders = json.dumps([*json.loads(env["STUB_GRADERS"]), odd])
                r = self.launch({**env, "STUB_GRADERS": graders}, *self.DECIDING, out="x.json")
                self.assertIn("no verdict on the deciding check c1/kind", r.stderr)
                self.assertEqual(self.first_row("x")["deciding"], ["kind"])
                os.remove(self.p("x.json"))
                os.remove(self.p("x.runs.jsonl"))

    def test_only_a_pass_of_the_judge_is_listed_for_a_deciding_check(self):
        self.deciding_case()
        self.launch(self.fails(self.REPLY), *self.DECIDING)  # a FAIL is already in judge_fails
        self.assertEqual((len(self.first_row()["judge_fails"]), self.passes()), (1, []))
        script = json.dumps([{"name": "kind", "passed": True, "weight": 1, "scored": True}])
        r = self.launch({**self.fails(self.REPLY), "STUB_GRADERS": script}, *self.DECIDING, out="script.json")
        self.assertEqual((self.passes("script"), r.stderr.count("deciding")), ([], 0))

    def test_regrade_keeps_the_deciding_checks_of_before(self):
        self.deciding_case()
        env = self.fails(self.REPLY, ("made", "last_message", "a good reply"), passed=True)
        self.launch(env, *self.DECIDING)
        self.ok("regrade", self.p("o.json"), "--max-cost-usd", "1", "--deciding", "c1/made", **env)
        self.assertEqual(self.first_row()["deciding"], ["kind", "made"])
        self.assertEqual([p["check"] for p in self.passes()], ["kind", "made"])

    def test_a_split_pass_that_is_confirmed_is_listed(self):
        self.deciding_case()
        env = self.fails(self.REPLY, passed=True)
        graders = json.loads(env["STUB_GRADERS"])
        graders[0]["judgeVotes"] = [True, False, True]
        r = self.launch({**env, "STUB_GRADERS": json.dumps(graders)}, *self.DECIDING)
        self.assertIn("PASS FAIL PASS -> PASS PASS PASS", r.stdout)

    def test_compare_warns_when_no_check_was_named_as_deciding(self):
        self.deciding_case()
        for out in ("old.json", "new.json"):
            self.launch(self.fails(self.REPLY, passed=True), out=out)
        r = self.ok("compare", self.p("cmp.md"), self.p("old.json"), self.p("new.json"))
        self.assertIn("no deciding check named", r.stderr)

    def test_compare_does_not_take_an_overturned_fail_for_a_pass(self):
        for out in ("old.json", "new.json"):
            self.launch(self.fails(self.REPLY), out=out)
        r = self.ok("compare", self.p("cmp.md"), self.p("old.json"), self.p("new.json"))
        self.assertNotIn("no deciding check named", r.stderr)

    def test_compare_reports_the_fails_of_a_summary_that_does_not_list_them(self):
        for out in ("old", "new"):
            self.launch(self.fails(self.REPLY), out=f"{out}.json")
            row = self.first_row(out)
            del row["judge_fails"]
            write(self.p(f"{out}.runs.jsonl"), json.dumps(row) + "\n")
        r = self.ok("compare", self.p("cmp.md"), self.p("old.json"), self.p("new.json"))
        self.assertIn("FAILs of the judge not read again", r.stderr)

    def test_regrade_reads_the_deciding_passes_that_run_left_or_did_not_know(self):
        self.deciding_case()
        env = self.fails(self.REPLY, passed=True)
        self.launch(env, *self.DECIDING, cap="0.015", out="left.json")
        self.launch(env, out="unknown.json")
        for out, more in (("left", ()), ("unknown", ("--deciding", "c1/kind"))):
            with self.subTest(out=out):
                self.ok("regrade", self.p(f"{out}.json"), "--max-cost-usd", "1", *more, **env)
                self.assertTrue(self.passes(out)[0]["second"]["passed"])
        calls = len(self.claude_calls())
        self.ok("regrade", self.p("unknown.json"), "--max-cost-usd", "1", "--deciding", "c1/kind", **env)
        self.assertEqual(len(self.claude_calls()), calls)  # not read a third time
        self.assertIn("c1/kid", self.refused("regrade", self.p("left.json"), "--max-cost-usd", "1", "--deciding", "c1/kid").stderr)
        self.assertIn("already read", self.refused("regrade", self.p("left.json"), "--max-cost-usd", "1",
                                                   "--second-judge", "claude-opus-5-6").stderr)

    def test_compare_counts_an_overturned_pass(self):
        self.deciding_case()
        bad = [(n, "last_message", "a bad reply") for n in ("kind", "made")]
        self.launch(self.fails(*bad, reply="a bad reply", passed=True), *self.DECIDING, out="old.json")
        self.launch(self.fails(self.REPLY, ("made", "last_message", "a good reply"), passed=True), *self.DECIDING, out="new.json")
        r = self.ok("compare", self.p("cmp.md"), self.p("old.json"), self.p("new.json"))
        self.assertIn("| c1 | kind | 0/1 | 1/1 |", read(self.p("cmp.md")))
        cell = self.table()
        self.assertEqual((cell("old", "PASSes overturned"), cell("new", "PASSes overturned")), ("1/1", "0/1"))
        self.assertEqual((cell("old", "Mean score"), cell("new", "Mean score")), ("0.50", "1.00"))
        self.assertNotIn("again", r.stderr)

    def test_compare_warns_when_a_deciding_pass_was_not_read(self):
        self.deciding_case()
        env = self.fails(self.REPLY, passed=True)
        self.launch(env, *self.DECIDING, out="old.json")
        self.launch(env, *self.DECIDING, "--second-judge", "none", out="new.json")
        r = self.ok("compare", self.p("cmp.md"), self.p("old.json"), self.p("new.json"))
        self.assertIn("not read again", r.stderr)
        self.assertIn("new: 1", r.stderr)
        self.assertNotIn("old: 1", r.stderr)

    def test_compare_warns_when_the_arms_have_other_deciding_checks(self):
        # Reading the PASSes of one arm only can only lower its score.
        self.deciding_case()
        env = self.fails(self.REPLY, passed=True)
        self.launch(env, *self.DECIDING, out="old.json")
        self.launch(env, out="new.json")
        r = self.ok("compare", self.p("cmp.md"), self.p("old.json"), self.p("new.json"))
        self.assertIn("deciding checks differ", r.stderr)
        self.assertIn("--deciding", r.stderr)
        self.assertEqual(self.table()("new", "PASSes overturned"), "n/a")
