"""Run: python3 docs/evidence/2026-12-30-stronger-judge/test_compare_judges.py (free, about 1 second)"""
import contextlib
import io
import json
import os
import re
import tempfile
import unittest

import compare_judges as c

HERE = os.path.dirname(os.path.abspath(__file__))
STUB = '''import json, os, sys
a = sys.argv[1:]; out, replies, judge = a[2], a[a.index("--replies") + 1], a[a.index("--judge-model") + 1]
open(os.environ["STUB_LOG"], "a").write(" ".join(a[a.index("--judge-model"):]) + "\\n")
v = []
for f in sorted(os.listdir(replies)):
    good = "good" in open(os.path.join(replies, f)).read() and "haiku" not in judge
    v.append({"reply": os.path.join(replies, f), "verdict": "PASS" if good else "FAIL", "votes": ["PASS" if good else "FAIL"] * 3})
if os.environ.get("STUB_DROP"): v = v[1:]
json.dump({"judge": judge, "cost_usd": 0.01, "run_errors": [], "verdicts": v}, open(out, "w"))
'''


def text_of(*path):
    with open(os.path.join(*path)) as f:
        return f.read()


def lines(path, rows):
    with open(path, "w") as f:
        f.writelines(json.dumps(r) + "\n" for r in rows)


class Bench(unittest.TestCase):
    """A traces folder with one run of the case `ship`: a check on the last message, one on a file."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work, self.traces = os.path.join(tmp.name, "work"), os.path.join(tmp.name, "traces")
        self.batch("arm", "good reply")
        self.batch("judge-check", "graded again")
        stub = os.path.join(tmp.name, "stub.py")
        with open(stub, "w") as f:
            f.write(STUB)
        self.log = os.environ["STUB_LOG"] = os.path.join(tmp.name, "log")
        os.environ.pop("STUB_DROP", None)
        old, c.GRADE = c.GRADE, stub
        self.addCleanup(setattr, c, "GRADE", old)

    def batch(self, arm, reply, evidence=None):
        batch = os.path.join(self.traces, arm, "20270101T000000Z-run")
        run = os.path.join(batch, "ship", "with-0")
        os.makedirs(os.path.join(run, "files", "out"))
        lines(os.path.join(run, "trace.jsonl"), [{"type": "assistant"}, {"type": "result", "result": reply}])
        with open(os.path.join(run, "files", "out", "a.md"), "w") as f:
            f.write("bad file")
        cfg = lambda name, focus: {"name": name, "config": {"focus": focus, "criteria": f"PASS if {name}"}}
        grade = lambda name, text: {"name": name, "judgeVotes": [True, False, True], "passed": True, "evidence": text}
        with open(os.path.join(batch, "result.json"), "w") as f:
            json.dump({"cases": [{"name": "ship", "graders": [cfg("says", "last_message"), cfg("writes", {"source": "file", "path": "out/a.md"}),
                                                              cfg("script", None)],
                                  "arms": {"with": [{"graders": [grade("says", evidence or reply), grade("writes", "bad file"),
                                                                 {"name": "script", "passed": True}]}]}}]}, f)

    def run_it(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            c.main(list(args))
        return out.getvalue()

    def read(self, verdict="PASS"):
        """What the reader writes."""
        ids = [r["id"] for r in c.load(self.work) if not r["reader"]]
        lines(os.path.join(self.work, "reader-verdicts.jsonl"), [{"id": i, "verdict": verdict, "certainty": "clear", "reason": "why"} for i in ids])

    def test_collect_takes_what_the_judge_read(self):
        self.run_it("collect", self.work, "--traces", self.traces)
        self.assertEqual({(r["check"], r["reply"], r["run"]) for r in c.load(self.work)},
                         {("says", "good reply", "arm/20270101T000000Z-run/ship/with-0"), ("writes", "bad file", "arm/20270101T000000Z-run/ship/with-0")})

    def test_collect_leaves_out_known_checks(self):
        known = os.path.join(self.traces, "known.jsonl")
        lines(known, [{"case": "ship", "check": "says"}])
        out = self.run_it("collect", self.work, "--traces", self.traces, "--known", known)
        self.assertEqual([r["check"] for r in c.load(self.work)], ["writes"])
        self.assertIn("1 new check", out)

    def test_collect_drops_a_reply_that_is_not_the_one_judged(self):
        self.batch("other", "good reply", evidence="another text")
        out = self.run_it("collect", self.work, "--traces", self.traces)
        self.assertEqual(len(c.load(self.work)), 3)
        self.assertIn("left out: 1", out)

    def test_the_reader_does_not_see_the_votes_nor_the_run(self):
        self.run_it("collect", self.work, "--traces", self.traces)
        pack = os.path.join(self.work, "judge-pack")
        text = "".join(text_of(pack, f) for f in os.listdir(pack))
        self.assertIn("good reply", text)
        self.assertIsNone(re.search(r"20270101|with-0|votes|says START", text))
        prompt = text_of(self.work, "reader-prompt.md")
        self.assertIn("2 verdicts in all", prompt)
        self.assertNotIn("<dir>", prompt)

    def test_again_keeps_the_verdicts_of_the_reader(self):
        old = os.path.join(self.traces, "old.jsonl")
        lines(old, [{"series": "s", "case": "ship", "check": "says", "run": "arm/20270101T000000Z-run/ship/with-0", "reader": "FAIL", "certainty": "clear"}])
        self.run_it("collect", self.work, "--traces", self.traces, "--again", old)
        self.assertEqual([(r["check"], r["reader"]) for r in c.load(self.work)], [("says", "FAIL")])

    def test_whole_path(self):
        self.run_it("collect", self.work, "--traces", self.traces)
        self.run_it("grade", self.work, "--max-cost-usd", "2")
        self.read()
        out = self.run_it("analyse", self.work)
        self.assertRegex(out, r"Haiku \| 2 \| 0 \| 2")
        self.assertRegex(out, r"Sonnet \| 1 \| 0 \| 1")
        rows = c.read_lines(os.path.join(self.work, "verdicts.jsonl"))
        self.assertEqual({(r["check"], r["haiku"], r["sonnet"], r["reason"]) for r in rows}, {("says", "FFF", "PPP", "why"), ("writes", "FFF", "FFF", "why")})

    def test_grade_goes_on_where_it_stopped_and_counts_what_was_spent(self):
        self.run_it("collect", self.work, "--traces", self.traces)
        self.run_it("grade", self.work, "--max-cost-usd", "2")
        os.remove(c.verdict_file(self.work, 0, "sonnet"))
        self.run_it("grade", self.work, "--max-cost-usd", "2")
        log = text_of(self.log).splitlines()
        self.assertEqual(len(log), 5)
        self.assertIn("--max-cost-usd 1.96", log[-1])

    def test_grade_stops_before_the_ceiling(self):
        self.run_it("collect", self.work, "--traces", self.traces)
        with self.assertRaisesRegex(SystemExit, "ceiling"):
            self.run_it("grade", self.work, "--max-cost-usd", "0.3")
        self.assertFalse(os.path.exists(self.log))

    def test_grade_refuses_a_result_with_a_missing_verdict(self):
        self.run_it("collect", self.work, "--traces", self.traces)
        os.environ["STUB_DROP"] = "1"
        with self.assertRaisesRegex(SystemExit, "without a verdict"):
            self.run_it("grade", self.work, "--max-cost-usd", "2")

    def test_analyse_refuses_a_missing_reader(self):
        self.run_it("collect", self.work, "--traces", self.traces)
        self.run_it("grade", self.work, "--max-cost-usd", "2")
        with self.assertRaisesRegex(SystemExit, "reader"):
            self.run_it("analyse", self.work)


class Published(unittest.TestCase):
    def test_figures_of_the_report(self):
        rows = c.read_lines(os.path.join(HERE, "verdicts.jsonl"))
        self.assertEqual(c.wrong(rows, "haiku"), (18, 7))
        self.assertEqual(c.wrong(rows, "sonnet"), (2, 4))
        self.assertEqual(c.wrong(rows, "both"), (1, 7))
        test = c.compare(rows, "haiku", "sonnet")
        self.assertEqual((test["ahead"], test["behind"], test["checks"]), (9, 0, 29))
        self.assertAlmostEqual(test["p"], .0039, places=4)
        self.assertAlmostEqual(c.compare(rows, "both", "sonnet")["p"], .75)

    def test_permutation(self):
        self.assertAlmostEqual(c.permutation([1] * 6), 2 / 64)
        self.assertAlmostEqual(c.permutation([1] * 5), 2 / 32)
        self.assertEqual(c.permutation([1, -1, 0]), 1)


if __name__ == "__main__":
    unittest.main()
