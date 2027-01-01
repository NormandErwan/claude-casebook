"""compare."""
import json
import os
import shutil

from ab_test_instructions import significance, trace_events
from cli_testcase import Base, ONE_RUN, read, result, write


class CompareTest(Base):
    """compare, on results of one launch per arm."""

    def test_compare(self):
        result(self.p("old.json"), [1, 3])
        result(self.p("new.json"), [2, 3])
        self.ok("compare", self.p("cmp.md"), self.p("old.json"), self.p("new.json"))
        table = read(self.p("cmp.md"))
        self.assertIn("| c0 | fired | 1/3 | 2/3 |", table)
        self.assertIn("**4/6** | **5/6**", table)
        self.assertIn("| old | 6 | 0 | n/a | 0.67 | 0.06 |", table)
        self.refused("compare", self.p("cmp.md"), self.p("old.json"), self.p("new.json"))
        result(self.p("short.json"), [1])
        self.refused("compare", self.p("cmp2.md"), self.p("old.json"), self.p("short.json"))

    def test_compare_counts_denials(self):
        result(self.p("old.json"), [1])
        result(self.p("new.json"), [1])
        write(self.p("new.runs.jsonl"), "\n".join(json.dumps(r) for r in (
            {"arm": "with", "denials": ["Bash"], "ungranted": []},
            {"arm": "with", "denials": [], "ungranted": ["Bash"]},
            {"arm": "with", "denials": [], "ungranted": []})) + "\n")
        self.ok("compare", self.p("cmp.md"), self.p("old.json"), self.p("new.json"))
        self.assertIn("| new | 3 | 0 | 2 |", read(self.p("cmp.md")))

    def test_compare_counts_denials_of_the_with_arm_only(self):
        for name, with_denials in (("old", []), ("new", ["Bash"])):
            result(self.p(f"{name}.json"), [1])
            self.edit_result(f"{name}.json", lambda d: d["cases"][0]["arms"].update(
                without=d["cases"][0]["arms"]["with"]))
            write(self.p(f"{name}.runs.jsonl"), "\n".join(json.dumps(r) for r in (
                {"arm": "with", "denials": with_denials, "ungranted": []},
                {"arm": "without", "denials": ["Bash"], "ungranted": []},
                {"arm": "without", "denials": [], "ungranted": ["Bash"]})) + "\n")
        self.ok("compare", self.p("cmp.md"), self.p("old.json"), self.p("new.json"))
        table = read(self.p("cmp.md"))
        self.assertIn("| old | 3 | 0 | 0 |", table)
        self.assertIn("| new | 3 | 0 | 1 |", table)

    def test_compare_counts_split_votes(self):
        result(self.p("a.json"), [3])
        result(self.p("b.json"), [3])
        result(self.p("c.json"), [3])
        d = json.loads(read(self.p("a.json")))
        votes = [[True] * 3, [True, False, True], [False, False, True]]
        for r, v in zip(d["cases"][0]["arms"]["with"], votes):
            r["graders"][0]["judgeVotes"] = v
        write(self.p("a.json"), json.dumps(d))
        d = json.loads(read(self.p("b.json")))  # a trimmed result keeps the votes as text
        for r in d["cases"][0]["arms"]["with"]:
            r["graders"][0]["explanation"] = "judge votes: PASS PASS FAIL"
        write(self.p("b.json"), json.dumps(d))
        self.ok("compare", self.p("t.md"), self.p("a.json"), self.p("b.json"), self.p("c.json"))
        rows = {l.split("|")[1].strip(): [c.strip() for c in l.split("|")[1:-1]]
                for l in read(self.p("t.md")).split("| Arm |")[1].splitlines()}
        self.assertEqual([rows[a][6] for a in "abc"], ["2/3", "3/3", "n/a"])

    def test_compare_none_score(self):
        result(self.p("old.json"), [1])
        result(self.p("new.json"), [2], score=False)
        self.ok("compare", self.p("cmp.md"), self.p("old.json"), self.p("new.json"))
        self.assertIn("| new | 3 | 0 | n/a | 0.00 |", read(self.p("cmp.md")))

    def arm(self, name, ran_on=(), override=None, case_model=None, version="x"):
        """A one-case result; `ran_on`: the models of the summary `run` writes, () for none."""
        result(self.p(f"{name}.json"), [2])
        def change(d):
            d["claudeVersion"], d["suite"] = version, {"modelOverride": override} if override else {}
            if case_model:
                d["cases"][0]["model"] = case_model
        self.edit_result(f"{name}.json", change)
        if ran_on:
            write(self.p(f"{name}.runs.jsonl"), "".join(
                json.dumps({"case": "c0", "arm": "with", "run": i, "models": [m]}) + "\n"
                for i, m in enumerate(ran_on)))

    def compare_models(self):
        """(last two cells of each arm's row, stderr, table) of `compare` on arms old and new."""
        out = self.p("cmp.md")
        r = self.ok("compare", out, self.p("old.json"), self.p("new.json"))
        table = read(out)
        rows = [[c.strip() for c in l.split("|")[1:-1]] for l in table.split("| Arm |")[1].splitlines()]
        return {c[0]: c[-2:] for c in rows if c and c[0] in ("old", "new")}, r.stderr, table

    def test_compare_warns_when_models_differ(self):
        self.arm("old", ["claude-sonnet-1"] * 3)
        self.arm("new", ["claude-opus-1"] * 3)
        cells, err, table = self.compare_models()
        self.assertEqual([cells["old"][0], cells["new"][0]], ["claude-sonnet-1", "claude-opus-1"])
        for text in (err, table):
            self.assertIn("WARNING models differ", text)
            self.assertIn("c0: old claude-sonnet-1, new claude-opus-1", text)
            self.assertIn("includes the effect of the model", text)
        self.assertIn("| c0 | fired | 2/3 | 2/3 |", table)

    def test_compare_does_not_warn_on_the_same_model(self):
        self.arm("old", ["claude-opus-1"] * 3)
        self.arm("new", ["claude-opus-1"] * 3)
        _, err, table = self.compare_models()
        self.assertNotIn("WARNING models differ", err + table)
        self.assertNotIn("cannot tell", err + table)

    def test_compare_shows_the_model_that_ran_not_the_requested_one(self):
        self.arm("old", ["claude-opus-1"], override="opus", case_model="claude-sonnet-1")
        self.arm("new", ["claude-opus-1"], case_model="opus")
        cells, err, _ = self.compare_models()
        self.assertEqual([cells["old"][0], cells["new"][0]], ["claude-opus-1"] * 2)
        self.assertNotIn("model", err)

    def test_compare_without_summary_shows_the_requested_model(self):
        self.arm("old", override="claude-opus-1", case_model="claude-sonnet-1")
        self.arm("new", case_model="claude-sonnet-1")
        cells, err, _ = self.compare_models()
        self.assertEqual(cells["old"][0], "claude-opus-1 (requested)")
        self.assertEqual(cells["new"][0], "claude-sonnet-1 (requested)")
        self.assertIn("WARNING models differ", err)

    def test_compare_cannot_tell_an_unknown_model_or_an_alias(self):
        for old, new in (({"ran_on": ["claude-opus-1"]}, {}), ({"ran_on": ["claude-opus-1"]}, {"override": "opus"}),
                         ({"override": "opus"}, {"override": "opus"}), ({}, {})):
            with self.subTest(old=old, new=new):
                for name, arm in (("old", old), ("new", new)):
                    if os.path.exists(self.p(f"{name}.runs.jsonl")):
                        os.remove(self.p(f"{name}.runs.jsonl"))
                    self.arm(name, **arm)
                cells, err, table = self.compare_models()
                self.assertEqual(cells["new"][0], "opus (requested)" if new else "unknown")
                for text in (err, table):
                    self.assertIn("cannot tell whether the arms ran on the same model", text)
                    self.assertNotIn("models differ", text)
                os.remove(self.p("cmp.md"))

    def test_compare_takes_two_forms_of_an_id_for_one_model(self):
        self.arm("old", ["claude-opus-1"])
        for asked in ("claude-opus-1-20251001", "claude-opus-1[1m]"):
            with self.subTest(asked=asked):
                self.arm("new", override=asked)
                cells, err, _ = self.compare_models()
                self.assertEqual(cells["new"][0], "claude-opus-1 (requested)")
                self.assertNotIn("model", err)
                os.remove(self.p("cmp.md"))

    def test_compare_reads_the_models_of_the_compared_runs_only(self):
        for name in ("old", "new"):
            self.arm(name, ["claude-opus-1"])
        with open(self.p("new.runs.jsonl"), "a") as f:
            f.write(json.dumps({"case": "c0", "arm": "without", "models": ["claude-sonnet-1"]}) + "\n")
        cells, err, _ = self.compare_models()
        self.assertEqual(cells["new"][0], "claude-opus-1")
        self.assertNotIn("model", err)

    def test_compare_shows_every_model_of_a_case(self):
        self.arm("old", ["claude-opus-1"], version=None)
        self.arm("new", ["claude-opus-1", "claude-sonnet-1"])
        cells, err, _ = self.compare_models()
        self.assertEqual(cells["new"][0], "claude-opus-1 + claude-sonnet-1")
        self.assertEqual(cells["old"][1], "unknown")
        self.assertIn("WARNING models differ", err)

    def test_compare_checks_models_case_by_case(self):
        for name, models in (("old", ("claude-a-1", "claude-b-1")), ("new", ("claude-b-1", "claude-a-1"))):
            result(self.p(f"{name}.json"), [1, 1])
            write(self.p(f"{name}.runs.jsonl"), "".join(
                json.dumps({"case": f"c{j}", "arm": "with", "models": [m]}) + "\n" for j, m in enumerate(models)))
        cells, err, _ = self.compare_models()
        self.assertEqual(cells["old"][0], cells["new"][0])
        self.assertIn("c0: old claude-a-1, new claude-b-1; c1: old claude-b-1, new claude-a-1", err)

    def test_compare_shows_the_claude_code_version_of_each_arm(self):
        self.arm("old", ["claude-opus-1"], version="2.1.1")
        self.arm("new", ["claude-opus-1"], version="2.1.2")
        cells, _, _ = self.compare_models()
        self.assertEqual([cells["old"][1], cells["new"][1]], ["2.1.1", "2.1.2"])

    def test_run_summary_names_the_model_for_compare(self):
        self.build("a-base")
        self.pilot("--model", "asked")
        self.ok("run", self.p("a-base"), self.p("o.json"), *ONE_RUN, "--model", "asked")
        self.assertEqual(json.loads(read(self.p("o.runs.jsonl")))["models"], ["claude-real-1"])

    def test_summary_models_are_those_of_the_main_agent(self):
        said = lambda model, parent=None: json.dumps(
            {"type": "assistant", "parent_tool_use_id": parent, "message": {"model": model, "content": []}})
        write(self.p("t.jsonl"), "\n".join((
            said("claude-main-1-20251001"), said("claude-main-1"), said("claude-sub-1", "tool-1"),
            said("<synthetic>"), '{"type": "assistant", "message": "odd"}')))
        self.assertEqual(trace_events.summarize(self.p("t.jsonl"))["models"], ["claude-main-1"])

    def edit_result(self, name, change):
        d = json.loads(read(self.p(name)))
        change(d)
        write(self.p(name), json.dumps(d))

    def assert_compare_refused(self, *texts):
        r = self.refused("compare", self.p("cmp.md"), self.p("old.json"), self.p("new.json"))
        for text in texts:
            self.assertIn(text, r.stderr)
        self.assertFalse(os.path.exists(self.p("cmp.md")))

    def test_compare_refuses_other_grader_names(self):
        result(self.p("old.json"), [1])
        result(self.p("new.json"), [2], graders=("fired", "extra"))
        self.assert_compare_refused("graders differ", "c0", "extra")

    def test_compare_refuses_reworded_grader(self):
        for name, text in (("old", "PASS if short."), ("new", "PASS if brief.")):
            result(self.p(f"{name}.json"), [1])
            self.edit_result(f"{name}.json", lambda d: d["cases"][0].update(
                graders=[{"name": "fired", "type": "llm", "graderMarkdown": text}]))
        self.assert_compare_refused("graders differ", "c0", "fired")

    def with_definitions(self, name, *configs):
        """A result with one case per config, its grader text stored."""
        result(self.p(f"{name}.json"), [1] * len(configs))
        def define(d):
            for case, config in zip(d["cases"], configs):
                case["graders"] = [{"name": "fired", "type": "regex", "config": {"pattern": config}}]
        self.edit_result(f"{name}.json", define)

    def test_compare_refuses_other_grader_config_in_a_later_case(self):
        self.with_definitions("old", "a", "b")
        self.with_definitions("new", "a", "changed")
        self.assert_compare_refused("graders differ", "c1", "fired")

    def test_compare_checks_a_third_arm(self):
        self.with_definitions("old", "a")
        self.with_definitions("new", "a")
        self.with_definitions("third", "changed")
        r = self.refused("compare", self.p("cmp.md"), *(self.p(f"{n}.json") for n in ("old", "new", "third")))
        self.assertIn("third", r.stderr)

    def test_compare_warns_when_grader_texts_are_not_stored(self):
        self.with_definitions("old", "a")
        result(self.p("new.json"), [1])
        r = self.ok("compare", self.p("cmp.md"), self.p("old.json"), self.p("new.json"))
        for out in (r.stderr, read(self.p("cmp.md"))):
            self.assertIn("grader texts not stored in new: only their names were compared", out)

    def test_compare_does_not_warn_when_texts_are_stored(self):
        self.with_definitions("old", "a")
        self.with_definitions("new", "a")
        r = self.ok("compare", self.p("cmp.md"), self.p("old.json"), self.p("new.json"))
        self.assertNotIn("not stored", r.stderr + read(self.p("cmp.md")))

    def test_compare_refuses_other_ablation(self):
        for name, mode in (("old", "none"), ("new", "with-without")):
            result(self.p(f"{name}.json"), [1])
            self.edit_result(f"{name}.json", lambda d: d.update(suite={"ablation": mode}))
        self.assert_compare_refused("--ablation", "old: none", "new: with-without")

    def test_compare_reads_ablation_from_arms_without_suite(self):
        result(self.p("old.json"), [1])
        result(self.p("new.json"), [1])
        self.edit_result("new.json", lambda d: d["cases"][0]["arms"].update(without=[]))
        self.assert_compare_refused("--ablation", "old: none", "new: with-without")

    def test_compare_accepts_arm_whose_runs_all_errored(self):
        result(self.p("old.json"), [1])
        result(self.p("new.json"), [1])
        def errored(d):
            for r in d["cases"][0]["arms"]["with"]:
                r.update(graders=[], error="boom", score=0.0)
        self.edit_result("new.json", errored)
        self.ok("compare", self.p("cmp.md"), self.p("old.json"), self.p("new.json"))
        self.assertIn("| new | 3 | 3 |", read(self.p("cmp.md")))

    def test_compare_errored_run_counts_as_fail(self):
        result(self.p("old.json"), [1])
        result(self.p("new.json"), [2])
        d = json.loads(read(self.p("new.json")))
        d["cases"][0]["arms"]["with"][0].update(graders=[], error="boom", score=0.0)
        write(self.p("new.json"), json.dumps(d))
        self.ok("compare", self.p("cmp.md"), self.p("old.json"), self.p("new.json"))
        table = read(self.p("cmp.md"))
        self.assertIn("| c0 | fired | 1/3 | 1/3 |", table)
        self.assertIn("| new | 3 | 1 |", table)

    def test_compare_reads_summary_of_any_result_name(self):
        result(self.p("old.json"), [1])
        result(self.p("new.result"), [1])
        write(self.p("new.result.runs.jsonl"), json.dumps({"arm": "with", "denials": ["Bash"]}) + "\n")
        self.ok("compare", self.p("cmp.md"), self.p("old.json"), self.p("new.result"))
        self.assertIn("| new | 3 | 0 | 1 |", read(self.p("cmp.md")))


class SeriesTest(Base):
    """compare: a series run in stages, and the p-value of its deciding checks."""

    def stage(self, folder, runs, **passes):
        """One result per arm in `folder`: `passes` gives, per arm, the passes of `kind` out of `runs`."""
        for arm, passed in passes.items():
            graders = lambda i: [{"name": "kind", "passed": i < passed}, {"name": "other", "passed": True}]
            write(self.p(f"{folder}/{arm}.json"), json.dumps({"claudeVersion": f"v-{folder}", "startedAt": folder, "costUsd": .5, "cases": [
                {"name": "c1", "arms": {"with": [{"score": 1.0, "error": None, "graders": graders(i)} for i in range(runs)]}}]}))

    def compare(self, *folders, deciding=("c1/kind",), check=True):
        """(stdout and stderr, the written table) of `compare` on arms old and new."""
        paths = [self.p(f"{folder}/{arm}.json") for arm in ("old", "new") for folder in folders]
        r = self.cli("compare", self.p("cmp.md"), *paths, *(x for d in deciding for x in ("--deciding", d)))
        if not check:
            self.assertNotEqual(r.returncode, 0, r.stdout)
            self.assertFalse(os.path.exists(self.p("cmp.md")))
            return r.stderr
        self.assertEqual(r.returncode, 0, r.stderr)
        table = read(self.p("cmp.md"))
        os.remove(self.p("cmp.md"))
        return r.stdout + r.stderr, table

    def test_fisher_known_values(self):
        for a, b, n, p in ((5, 0, 5, .0079), (5, 1, 5, .0476), (5, 2, 5, .1667), (3, 1, 4, 34 / 70), (3, 3, 5, 1),
                           (10, 5, 10, .0325), (15, 10, 15, .0421), (15, 11, 15, .0996)):
            self.assertAlmostEqual(significance.fisher(a, b, n), p, places=4, msg=(a, b, n))
            self.assertEqual(significance.fisher(a, b, n), significance.fisher(b, a, n))

    def test_first_look(self):
        for old, new, p, said in ((0, 5, "0.008", "clear gap: new passes more often"), (5, 0, "0.008", "clear gap: old passes more often"),
                                  (2, 5, "0.17", "go on to 15"), (1, 5, "0.048", "go on to 15"), (3, 3, "1.00", "go on to 15")):
            with self.subTest(old=old, new=new):
                self.stage("s1", 5, old=old, new=new)
                for text in self.compare("s1"):
                    line = next(l for l in text.splitlines() if "c1/kind" in l)
                    self.assertIn(p, line)
                    self.assertIn(said, line)
                    self.assertIn("first look", line)

    def test_second_look_adds_up_the_stages(self):
        self.stage("s1", 5, old=2, new=5)
        self.stage("s2", 5, old=3, new=5)
        self.stage("s3", 5, old=4, new=5)
        _, table = self.compare("s1", "s2", "s3")
        self.assertIn("| c1 | kind | 9/15 | 15/15 |", table)
        self.assertRegex(table, r"c1/kind .*0\.017.*second and last look.*clear gap: new")
        self.assertIn("| old | 15 | 0 | n/a | 1.00 | 1.50 |", table)
        self.assertIn("old = " + self.p("s1/old.json"), table)

    def test_no_gap_seen_after_the_last_look(self):
        self.stage("s1", 15, old=11, new=15)
        for text in self.compare("s1"):
            self.assertIn("no gap seen", text)
            self.assertNotIn("clear gap", text)

    def test_a_p_value_just_above_the_threshold_does_not_read_as_equal_to_it(self):
        self.stage("s1", 15, old=2, new=8)
        self.assertRegex(self.compare("s1")[1], r"0\.0502 .*no gap seen")

    def test_other_numbers_of_runs_give_no_conclusion(self):
        for runs in (3, 10, 20):
            with self.subTest(runs=runs):
                self.stage("s1", runs, old=0, new=runs)
                for text in self.compare("s1"):
                    line = next(l for l in text.splitlines() if "c1/kind" in l)
                    self.assertIn("no conclusion", line)
                    self.assertNotIn("clear gap", line)
                    self.assertNotIn("go on", line)

    def test_never_says_that_the_texts_are_the_same(self):
        for runs, old, new in ((5, 0, 5), (5, 5, 5), (10, 10, 10), (15, 0, 15), (15, 15, 15)):
            self.stage("s1", runs, old=old, new=new)
            for text in self.compare("s1"):
                text = "\n".join(l for l in text.splitlines() if "WARNING" not in l)
                self.assertNotRegex(text.lower(), "same|identical|equivalent|no difference|no effect")
                self.assertIn("luck only", text)

    def test_thresholds_are_divided_by_the_number_of_deciding_checks(self):
        self.stage("s1", 5, old=0, new=5)
        _, table = self.compare("s1", deciding=("c1/kind", "c1/other"))
        self.assertRegex(table, r"c1/kind .*0\.008.*0\.005.*go on to 15")
        self.stage("s1", 15, old=10, new=15)
        self.assertRegex(self.compare("s1")[1], r"c1/kind .*0\.042.*clear gap")
        self.assertRegex(self.compare("s1", deciding=("c1/kind", "c1/other"))[1], r"c1/kind .*0\.042.*0\.025.*no gap seen")

    def test_p_value_of_the_named_checks_only(self):
        self.stage("s1", 5, old=0, new=5)
        out, table = self.compare("s1")
        self.assertNotIn("c1/other", out + table)
        out, table = self.compare("s1", deciding=())
        self.assertNotIn("p-value", out + table)

    def test_refuses_arms_with_different_numbers_of_runs(self):
        self.stage("s1", 5, old=0, new=5)
        self.stage("s2", 4, old=0)
        self.stage("s2", 5, new=5)
        for deciding in ((), ("c1/kind",)):
            err = self.compare("s1", "s2", deciding=deciding, check=False)
            self.assertIn("c1: old 9, new 10", err)

    def test_refuses_what_it_cannot_test(self):
        self.stage("s1", 5, old=0, new=5, third=5)
        old, new, third = (self.p(f"s1/{a}.json") for a in ("old", "new", "third"))
        for args, why in (((old, new, "--deciding", "c1/kid"), "no such check"),
                          ((old, new, third, "--deciding", "c1/kind"), "two arms"),
                          ((old, new, "--decidng", "c1/kind"), "--decidng"),
                          ((old, new, old), "given twice"),
                          ((old, os.path.join(self.p("s1"), "..", "s1", "old.json")), "given twice")):
            self.assertIn(why, self.refused("compare", self.p("cmp.md"), *args).stderr)
        self.stage("s2", 5, old=0)
        self.assertIn("only one arm", self.refused("compare", self.p("cmp.md"), old, self.p("s2/old.json")).stderr)

    def test_refuses_a_stage_with_other_graders(self):
        self.stage("s1", 5, old=0, new=5)
        self.stage("s2", 5, old=0, new=5)
        self.edit("s2/new.json", lambda d: [r["graders"].pop() for r in d["cases"][0]["arms"]["with"]])
        self.assertIn("graders differ", self.compare("s1", "s2", check=False))

    def edit(self, name, change):
        d = json.loads(read(self.p(name)))
        change(d)
        write(self.p(name), json.dumps(d))

    def test_warns_of_runs_without_a_verdict(self):
        # An error counts as a FAIL: errors in one arm alone can make a gap.
        self.stage("s1", 5, old=5, new=5)
        self.edit("s1/old.json", lambda d: [r.update(graders=[], error="boom") for r in d["cases"][0]["arms"]["with"]])
        out, table = self.compare("s1")
        for text in (out, table):
            self.assertRegex(text, r"WARNING .*c1/kind.*old: 5")
            self.assertIn("clear gap", text)

    def test_warns_of_checks_that_never_ran_in_either_arm(self):
        # Without a vote, `claude plugin eval` stores a check as failed, with the reason.
        for arm in ("old", "new"):
            for why in ("skipped: cost ceiling reached", "grader threw: Error"):
                with self.subTest(arm=arm, why=why):
                    self.stage("s1", 5, old=5, new=5)
                    self.edit(f"s1/{arm}.json", lambda d: [r["graders"][0].update(passed=False, explanation=why)
                                                          for r in d["cases"][0]["arms"]["with"]])
                    self.assertRegex(self.compare("s1")[0], f"WARNING runs without a verdict .*c1/kind.*{arm}: 5")

    def test_warns_of_a_judge_check_without_votes(self):
        self.stage("s1", 5, old=0, new=5)
        for arm in ("old", "new"):
            self.edit(f"s1/{arm}.json", lambda d: d["cases"][0].update(graders=[{"name": "kind", "type": "llm"}, {"name": "other", "type": "regex"}]))
        self.edit("s1/new.json", lambda d: [r["graders"][0].update(judgeVotes=[True] * 3) for r in d["cases"][0]["arms"]["with"]])
        self.assertRegex(self.compare("s1")[0], r"without a verdict .*c1/kind.*\(old: 5\)")

    def test_warns_of_a_launch_of_more_than_five_runs(self):
        self.stage("s1", 15, old=10, new=15)
        self.assertRegex(self.compare("s1")[0], "WARNING more than 5 runs of c1 in one launch")
        for folder in ("s1", "s2", "s3"):
            self.stage(folder, 5, old=0, new=5)
        self.assertNotIn("in one launch", self.compare("s1", "s2", "s3")[0])

    def test_refuses_a_copy_of_a_stage(self):
        self.stage("s1", 5, old=0, new=5)
        shutil.copytree(self.p("s1"), self.p("s2"))
        self.assertIn("given twice", self.compare("s1", "s2", check=False))

    def test_warns_of_a_deciding_check_that_run_was_not_given(self):
        self.stage("s1", 5, old=0, new=5)
        for arm in ("old", "new"):
            self.summary(f"s1/{arm}", [])
        self.assertIn("`run` was given no deciding check", self.compare("s1")[0])

    def test_adds_up_the_summaries_of_the_stages(self):
        for folder in ("s1", "s2"):
            self.stage(folder, 5, old=0, new=5)
            for arm in ("old", "new"):
                self.summary(f"{folder}/{arm}", ["kind"], denials=["Bash"], second_judge_usd=.02)
        row = lambda: next(l for l in self.compare("s1", "s2")[1].splitlines() if l.startswith("| old | 10"))
        self.assertIn("| old | 10 | 0 | 10 | 1.00 | 1.20 |", row())
        self.assertIn("v-s1 + v-s2", row())
        os.remove(self.p("s2/old.runs.jsonl"))
        self.assertIn("| old | 10 | 0 | n/a | 1.00 | 1.10 |", row())

    def summary(self, name, deciding, model="claude-opus-1", **more):
        write(self.p(f"{name}.runs.jsonl"), "".join(json.dumps(
            {"case": "c1", "arm": "with", "run": i, "models": [model], "judge_fails": [], "deciding": deciding, **more}) + "\n" for i in range(5)))

    def test_warns_when_the_runs_named_other_deciding_checks(self):
        self.stage("s1", 5, old=0, new=5)
        for arm in ("old", "new"):
            self.summary(f"s1/{arm}", ["kind", "other"])
        self.assertIn("`run` was given c1/kind, c1/other", self.compare("s1")[0])
        self.assertNotIn("was given", self.compare("s1", deciding=("c1/kind", "c1/other"))[0])

    def test_warnings_name_the_stage(self):
        for folder in ("s1", "s2"):
            self.stage(folder, 5, old=0, new=5)
            for arm in ("old", "new"):
                self.summary(f"{folder}/{arm}", ["kind"])
        self.assertNotIn("WARNING models", self.compare("s1", "s2")[0])
        self.summary("s2/new", [], model="claude-sonnet-1")
        out, table = self.compare("s1", "s2")
        self.assertRegex(out, "WARNING models differ.*s2/new.json claude-sonnet-1")
        self.assertRegex(out, "WARNING deciding checks differ.*s2/new.json: none")
        self.assertRegex(table, r"\| new \| 10 .*claude-opus-1 \+ claude-sonnet-1")
