"""Self-test of ab-test-instructions.py (no model call; `claude` is a stub on PATH).

Run: python3 -m unittest discover -s plugins/ab-test-instructions/skills/ab-test-instructions/scripts
"""
import contextlib
import glob
import io
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

from ab_test_instructions import (cases, claude_process, deciding, flags, judge_launch, kept_traces, second_judge, secret_scan, significance, temp_dirs, trace_events)
from ab_test_instructions.commands import preflight, run

HERE = os.path.dirname(os.path.abspath(__file__))
CLI = os.path.join(HERE, "ab-test-instructions.py")

# Stub `claude`: logs its args. With `--json OUT` it writes a result whose one
# run points at a trace in a new $TMPDIR/<STUB_PREFIX>* dir; the trace is
# STUB_EVENTS (a file, "@ROOT@" -> that dir) or an init event and one Skill
# call. STUB_GRADERS: each run's graders, as JSON. The case has --runs runs per arm, or STUB_RUNS (a partial result). The
# dir also holds a workspace (home/cwd) and a session config, both with a
# credentials file. STUB_ERROR is the run's error. STUB_DIE: no result file, or
# "wait" to hang; "graceful" hangs, then takes 1 s after SIGTERM to write its
# result. STUB_CUT: a truncated result file. STUB_EXTRA: a second trace that the
# result does not list. STUB_VERSION: Claude Code's version;
# STUB_JUDGE: a judge that votes PASS on a stored reply holding "good", and
# "split" makes it two votes to one; the arm's texts are copied to that dir. It answers only a launch
# that grades stored replies. STUB_MUTE: a check it leaves without a vote. STUB_JUDGE_ERROR: the error of
# that launch's run. STUB_CHECKS: the graders of the case, as JSON.
# With the key of the delivery check, it logs its call to STUB_LOG + ".dry" and sends a request made from the prompt of
# the case: as Claude Code does, or with the text "cut", "after" the request, in a "system" message, or "none" at all
# (STUB_SENT). STUB_SEEN: the plugin dir of a launch is copied there. STUB_REPORT: a report it leaves in that dir.
# STUB_SAID: the whole output of `claude --version`. STUB_NO_PATH: the run lists no trace. Otherwise it prints STUB_LOAD (the load check). Exits STUB_RC.
STUB = r'''#!PYTHON
import json, os, signal, sys, tempfile, time
e = os.environ
version = e.get("STUB_VERSION", "x")
if sys.argv[1:] == ["--version"]:
    print(e.get("STUB_SAID", version + " (Claude Code)"))
    sys.exit()
if e.get("ANTHROPIC_API_KEY") == "delivery-check":
    import urllib.request
    a = sys.argv[1:]
    with open(e["STUB_LOG"] + ".dry", "a") as f:
        f.write(json.dumps({"args": a, "env": dict(e)}) + "\n")
    def send(messages):
        try:
            urllib.request.build_opener(urllib.request.ProxyHandler({})).open(urllib.request.Request(
                e["ANTHROPIC_BASE_URL"] + "/v1/messages?beta=true", json.dumps({"messages": messages}).encode()))
        except OSError:
            pass
        sys.exit(1)
    if a[0] == "-p":  # a real CLAUDE.md: its comments are not sent
        if e.get("STUB_DRY_WAIT"):
            with open(e["STUB_DRY_WAIT"], "w") as f:
                f.write(str(os.getpid()))
            time.sleep(60)
        with open("CLAUDE.md") as f:
            rules = "".join(l for l in f if not l.startswith("<!--")).strip()
        where = os.path.join(os.getcwd(), "CLAUDE.md")
        send([{"role": "user", "content": ([{"type": "text", "text": "<system-reminder>\nFollow these.\n\n"
              + e.get("STUB_PARENT", "") + "Contents of " + where + ":\n\n" + rules + e.get("STUB_AFTER", "")
              + "\n</system-reminder>\n"}] if rules else []) + [{"type": "text", "text": a[1]}]}])
    with open(os.path.join(a[2], "evals", a[a.index("--case") + 1], "prompt.md")) as f:
        text, end, ask = f.read().partition("</system-reminder>\n\n")
    text, mode = text[text.index("<system-reminder>"):] + end, e.get("STUB_SENT")
    tempfile.mkdtemp(prefix="claude-eval-")  # what plugin eval leaves, even without --keep-temp
    with open(os.path.join([a[i + 1] for i, x in enumerate(a) if x == "--output-dir"][-1], "report.html"), "w") as f:
        f.write("no model here")
    parts = [{"type": "text", "text": text[:60] if mode == "cut" else text}, {"type": "text", "text": ask}]
    if mode == "after":
        parts.reverse()
    messages = [{"role": "user", "content": parts}]
    if mode == "system":
        messages = [{"role": "system", "content": text}, {"role": "user", "content": ask}]
    if mode != "none":
        send(messages)
    sys.exit(1)
with open(e["STUB_LOG"], "a") as f:
    f.write(json.dumps(sys.argv[1:]) + "\n")
a = sys.argv[1:]
def val(name, default):
    for i, x in enumerate(a):
        if x.split("=")[0] == name:
            return x.split("=", 1)[1] if "=" in x else a[i + 1]
    return default
if "--json" in a:
    if e.get("STUB_SEEN"):
        import shutil
        shutil.copytree(a[2], e["STUB_SEEN"], ignore=lambda d, names: {"up"})
    if e.get("STUB_REPORT"):
        os.makedirs(os.path.join(a[2], "evals", "results", "t1"))
        with open(os.path.join(a[2], "evals", "results", "t1", "report.html"), "w") as f:
            f.write(e["STUB_REPORT"])
    root = tempfile.mkdtemp(prefix=e.get("STUB_PREFIX", "claude-eval-"))
    os.makedirs(os.path.join(root, "out"))
    trace = os.path.join(root, "out", "trace.jsonl")
    ws = os.path.join(root, "home", "cwd")
    for rel, text in {"report.md": "made by the run", ".git/HEAD": "ref", ".credentials.json": "KEY",
                      "../.claude/.credentials.json": "KEY", "../.claude/settings.json": "{}"}.items():
        path = os.path.normpath(os.path.join(ws, rel))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)
    if e.get("STUB_WINDOWS"):  # a kept file with Windows line endings
        with open(os.path.join(ws, "windows.md"), "wb") as f:
            f.write(b"made\r\nby the run")
    os.symlink(e["STUB_LOG"], os.path.join(ws, "outside"))
    if e.get("STUB_EVENTS"):
        events = open(e["STUB_EVENTS"]).read().replace("@ROOT@", root)
    else:
        events = json.dumps({"type": "system", "subtype": "init", "cwd": ws}) + "\n"
        events += json.dumps({"type": "assistant", "message": {"model": "claude-real-1", "content": [
            {"type": "tool_use", "id": "1", "name": "Skill", "input": {"skill": "a:alpha"}}]}}) + "\n"
    with open(trace, "w") as f:
        f.write(events)
    if e.get("STUB_EXTRA"):
        extra = tempfile.mkdtemp(prefix="claude-eval-extra-")
        os.makedirs(os.path.join(extra, "out"))
        with open(os.path.join(extra, "out", "trace.jsonl"), "w") as f:
            f.write("{}\n")
    if e.get("STUB_CUT"):
        with open(a[a.index("--json") + 1], "w") as f:
            f.write('{"cases": [')
        sys.exit(0)
    if e.get("STUB_DIE") == "graceful":
        got = []
        signal.signal(signal.SIGTERM, lambda *_: got.append(1))
        for _ in range(300):
            if got:
                break
            time.sleep(0.1)
        time.sleep(1)
    elif e.get("STUB_DIE"):
        print("stub: died", file=sys.stderr)
        time.sleep(30 if e["STUB_DIE"] == "wait" else 0)
        sys.exit(137)
    case = val("--case", "c1")
    stored = os.path.isdir(os.path.join(a[2], "evals", "stored-replies"))
    with open(a[a.index("--json") + 1], "w") as f:
        run = {"score": 1.0, "costUsd": 0.01, "error": e.get("STUB_JUDGE_ERROR" if stored else "STUB_ERROR"), "tracePath": None if e.get("STUB_NO_PATH") else trace,
               "graders": [] if stored else json.loads(e.get("STUB_GRADERS", "[]"))}
        if stored and e.get("STUB_JUDGE"):
            import glob, re, shutil, subprocess
            shutil.rmtree(e["STUB_JUDGE"], ignore_errors=True)
            shutil.copytree(a[2], e["STUB_JUDGE"])
            (d,) = glob.glob(os.path.join(a[2], "evals", "*"))
            subprocess.run(["bash", os.path.join(d, "scaffold.sh")], cwd=ws, env={"PATH": e["PATH"]}, check=True)
            for g in sorted(glob.glob(os.path.join(d, "graders", "*.md"))):
                path = re.search(r"replies/[^\s\"'}]+", open(g).read())[0]
                reply = open(os.path.join(ws, path)).read()
                votes = ["good" in reply] * 3
                if "split" in reply:
                    votes[1] = not votes[1]
                name = os.path.basename(g)[:-3]
                if name != e.get("STUB_MUTE"):
                    run["graders"].append({"name": name, "passed": sum(votes) > 1, "judgeVotes": votes})
        runs = [run] * int(e.get("STUB_RUNS") or val("--runs", 1))
        arms = ("with", "without") if val("--ablation", "") == "with-without" else ("with",)
        json.dump({"claudeVersion": version, "costUsd": 0.01, "partial": "STUB_RUNS" in e,
                   "cases": [{"name": "c1" if "*" in case else case, "graders": json.loads(e.get("STUB_CHECKS", "[]")), "arms": {arm: runs for arm in arms}}]}, f)
else:
    print(e.get("STUB_LOAD", "1 case loaded"))
sys.exit(int(e.get("STUB_RC", "0")))
'''.replace("PYTHON", sys.executable)


# A run whose count matches the single case c1.
ONE_RUN = ("--max-cost-usd", "1", "--runs", "1", "--expect-runs", "1")


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)


def read(path):
    with open(path) as f:
        return f.read()


def result(path, fired, graders=("fired",), score=True):
    """Result JSON: case c<j> has 3 runs, the first fired[j] pass each grader."""
    runs = lambda k: [{"score": float(i < k) if score else None, "costUsd": .01, "error": None,
                       "graders": [{"name": g, "passed": i < k} for g in graders]}
                      for i in range(3)]
    with open(path, "w") as f:
        json.dump({"claudeVersion": "x", "costUsd": .06, "cases": [
            {"name": f"c{j}", "arms": {"with": runs(k)}} for j, k in enumerate(fired)]}, f)


class Base(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.t, True)
        self.bin = os.path.join(self.t, "bin")
        write(os.path.join(self.bin, "claude"), STUB)
        os.chmod(os.path.join(self.bin, "claude"), 0o755)
        self.log = self.p("claude.log")
        self.tmp = self.p("tmp")  # TMPDIR of the CLI and the stub
        os.makedirs(self.tmp)
        # self.tmp may sit under /tmp: AB_TEST_INSTRUCTIONS_TMPDIR keeps move_tmpdir on it.
        self.env = dict(os.environ, PATH=self.bin + os.pathsep + os.environ.get("PATH", ""),
                        STUB_LOG=self.log, TMPDIR=self.tmp, AB_TEST_INSTRUCTIONS_TMPDIR=self.tmp,
                        AB_TEST_INSTRUCTIONS_TRACES=self.p("traces"))
        write(self.p("skills/alpha/SKILL.md"), "---\nname: alpha\n---\nA\n")
        write(self.p("skills/beta/SKILL.md"), "---\nname: beta\n---\nB\n")
        write(self.p("base.md"), "# Rules\n\n- Reply in French.\n- Reply in French.\n- Be brief.\n")
        write(self.p("evals/c1/case.yaml"), 'schema_version: "1.0"\nname: "c1"\n')
        write(self.p("evals/c1/prompt.md"), "---\nmax_turns: 3\n---\n\nRename the column.\n")

    def p(self, rel):
        return os.path.join(self.t, rel)

    def cli(self, *args, **env):
        return subprocess.run([sys.executable, CLI, *args], env=dict(self.env, **env),
                              capture_output=True, text=True, stdin=subprocess.DEVNULL)

    def ok(self, *args, **env):
        r = self.cli(*args, **env)
        self.assertEqual(r.returncode, 0, f"{args}: {r.stdout}{r.stderr}")
        return r

    def refused(self, *args, **env):
        r = self.cli(*args, **env)
        self.assertNotEqual(r.returncode, 0, f"should fail: {args}: {r.stdout}")
        return r

    def build(self, name, md="base.md"):
        return self.ok("build", "--out", self.p(name), "--claude-md", self.p(md),
                       "--skills", self.p("skills"), "--evals", self.p("evals"))

    def pilot(self, *flags, name="a-base", **env):
        """A successful preflight of the arm; the call log then starts empty."""
        arm = self.p(name)
        ev = [{"subtype": "init", "cwd": "@ROOT@/home/cwd",
               "skills": [f"{name}:{s}" for s in os.listdir(os.path.join(arm, "skills"))]}]
        write(self.p("pilot.jsonl"), "".join(json.dumps(e) + "\n" for e in ev))
        r = self.ok("preflight", arm, "c1", *flags, STUB_EVENTS=self.p("pilot.jsonl"), **env)
        os.remove(self.log)
        return r

    def without_claude_md(self):
        """a-base as an arm that tests no CLAUDE.md, piloted."""
        os.remove(self.p("a-base/claude-md.txt"))
        self.pilot()

    def kept(self, kind, traces="traces", case="c1"):
        """The one run dir kept under <traces>/a-base/<timestamp>-<kind>/."""
        (d,) = glob.glob(os.path.join(self.p(traces), "a-base", f"*-{kind}", case, "with-0"))
        return d

    def claude_calls(self):
        if not os.path.exists(self.log):
            return []
        return [json.loads(l) for l in read(self.log).splitlines()]


class AbTest(Base):
    def test_help(self):
        for args in (["-h"], ["build", "--help"], ["run", "x", "y", "-h"]):
            r = self.cli(*args)
            self.assertEqual(r.returncode, 0, args)
            self.assertIn("usage:", r.stdout)
        self.assertEqual(self.claude_calls(), [])

    # build

    def test_build_layout(self):
        self.build("a-base")
        self.assertTrue(os.path.isfile(self.p("a-base/skills/alpha/SKILL.md")))
        self.assertEqual(read(self.p("a-base/claude-md.txt")), read(self.p("base.md")))
        self.assertFalse(os.path.exists(self.p("a-base/hooks")))
        self.assertIn('"name": "a-base"', read(self.p("a-base/.claude-plugin/plugin.json")))
        self.assertTrue(os.path.isfile(self.p("a-base/evals/c1/case.yaml")))

    def test_build_refuses_existing_out(self):
        self.build("a-base")
        self.refused("build", "--out", self.p("a-base"))

    def test_build_refuses_bad_name(self):
        self.refused("build", "--out", self.p("Bad_Name"))
        self.assertFalse(os.path.exists(self.p("Bad_Name")))

    def test_build_later_skills_win(self):
        write(self.p("skills2/alpha/SKILL.md"), "---\nname: alpha\n---\nA2\n")
        self.ok("build", "--out", self.p("arm"), "--skills", self.p("skills"),
                "--skills", self.p("skills2"))
        self.assertIn("A2", read(self.p("arm/skills/alpha/SKILL.md")))
        self.assertTrue(os.path.isfile(self.p("arm/skills/beta/SKILL.md")))

    def test_build_leaves_out_skill_evals(self):
        # plugin eval would load them as cases of the arm.
        write(self.p("skills/alpha/evals/old/case.yaml"), "name: old\n")
        write(self.p("skills/alpha/references/note.md"), "n")
        self.build("a-base")
        self.assertFalse(os.path.exists(self.p("a-base/skills/alpha/evals")))
        self.assertTrue(os.path.isfile(self.p("a-base/skills/alpha/references/note.md")))
        self.assertTrue(os.path.isfile(self.p("a-base/evals/c1/case.yaml")))

    # edit: one match edits; 0 or 2 matches refuse and leave the file

    def test_edit(self):
        new = self.p("new.md")
        shutil.copy(self.p("base.md"), new)
        self.refused("edit", new, "- Reply in French.", "- Reply in English.")
        self.refused("edit", new, "absent", "x")
        self.assertEqual(read(new), read(self.p("base.md")), "refused edit changed the file")
        self.ok("edit", new, "- Be brief.", "- Be thorough.")
        self.assertIn("- Be thorough.", read(new))
        self.build("a-new", "new.md")

    def test_edit_at_path(self):
        new = self.p("new.md")
        shutil.copy(self.p("base.md"), new)
        write(self.p("old.txt"), "- Be brief.")
        write(self.p("rep.txt"), "- Be thorough.")
        self.ok("edit", new, "@" + self.p("old.txt"), "@" + self.p("rep.txt"))
        self.assertIn("- Be thorough.", read(new))

    # diff

    def test_diff(self):
        self.build("a-base")
        shutil.copy(self.p("base.md"), self.p("new.md"))
        self.ok("edit", self.p("new.md"), "- Be brief.", "- Be thorough.")
        self.build("a-new", "new.md")
        self.ok("diff", self.p("a-base"), self.p("a-new"), "claude-md.txt")
        self.refused("diff", self.p("a-base"), self.p("a-new"), "skills")
        shutil.rmtree(self.p("a-new/skills/beta"))
        self.refused("diff", self.p("a-base"), self.p("a-new"), "claude-md.txt")
        self.ok("diff", self.p("a-base"), self.p("a-new"), "claude-md.txt", "skills/beta")

    def test_diff_arm_name_prefix(self):
        self.build("a-base")
        shutil.copytree(self.p("a-base"), self.p("a-base-2"))
        write(self.p("a-base-2/extra/g"), "")
        self.ok("diff", self.p("a-base"), self.p("a-base-2"), "extra")

    def test_diff_refuses_identical(self):
        self.build("a-base")
        shutil.copytree(self.p("a-base"), self.p("a-same"))
        self.refused("diff", self.p("a-base"), self.p("a-same"), "hooks")

    def test_diff_ignores_name_and_results(self):
        self.build("a-base")
        self.build("a-other")
        write(self.p("a-other/evals/results/r.json"), "{}")
        r = self.refused("diff", self.p("a-base"), self.p("a-other"), "hooks")
        self.assertIn("identical", r.stderr)

    # run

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

    def test_run_puts_claude_md_before_the_request(self):
        self.build("a-base")
        self.pilot()
        self.ok("run", self.p("a-base"), self.p("o.json"), *ONE_RUN, STUB_SEEN=self.p("seen"))
        self.assertEqual(read(self.p("seen/evals/c1/prompt.md")),
                         "---\nmax_turns: 3\n---\n\n<system-reminder>\nFollow these.\n\nContents of CLAUDE.md:\n\n" + read(self.p("base.md"))
                         + "</system-reminder>\n\nRename the column.\n")
        self.assertFalse(os.path.exists(self.p("seen/claude-md.txt")))
        self.assertTrue(os.path.isfile(self.p("seen/skills/alpha/SKILL.md")))
        self.assertEqual(read(self.p("a-base/evals/c1/prompt.md")), read(self.p("evals/c1/prompt.md")))
        self.assertEqual(os.listdir(self.tmp), [], "temp dir not removed")

    def test_claude_md_before_a_prompt_with_windows_line_endings(self):
        self.build("a-base")
        with open(self.p("a-base/evals/c1/prompt.md"), "wb") as f:
            f.write(b"\xef\xbb\xbf---\r\nmax_turns: 3\r\n---\r\n\r\nRename it.\r\n")
        self.pilot()
        self.ok("run", self.p("a-base"), self.p("o.json"), *ONE_RUN, STUB_SEEN=self.p("seen"))
        sent = read(self.p("seen/evals/c1/prompt.md"))
        self.assertTrue(sent.startswith("---\nmax_turns: 3\n---\n\n<system-reminder>\n"), sent[:80])
        self.assertTrue(sent.endswith("</system-reminder>\n\nRename it.\n"), sent[-80:])

    def test_run_keeps_the_report_of_plugin_eval(self):
        self.build("a-base")
        self.pilot()
        self.ok("run", self.p("a-base"), self.p("o.json"), *ONE_RUN, STUB_REPORT="<html>")
        self.assertEqual(read(self.p("a-base/evals/results/t1/report.html")), "<html>")

    def test_report_that_cannot_be_copied_does_not_lose_the_run(self):
        self.build("a-base")
        self.pilot()
        write(self.p("a-base/evals/results/t1"), "a file in the way")
        r = self.ok("run", self.p("a-base"), self.p("o.json"), *ONE_RUN, STUB_REPORT="<html>")
        self.assertIn("WARNING reports of plugin eval not kept", r.stderr)
        self.assertTrue(os.path.isfile(self.p("o.runs.jsonl")))

    def test_claude_md_sent_as_claude_code_renders_it(self):
        write(self.p("base.md"), "<!-- for maintainers -->\n- Be brief.\n")
        self.build("a-base")
        self.pilot()
        self.ok("run", self.p("a-base"), self.p("o.json"), *ONE_RUN, STUB_SEEN=self.p("seen"))
        sent = read(self.p("seen/evals/c1/prompt.md"))
        self.assertIn("- Be brief.", sent)
        self.assertNotIn("maintainers", sent)

    def test_rules_of_other_folders_left_out(self):
        self.build("a-base")
        mine = "Contents of /home/me/.claude/CLAUDE.md:\n\n- My own rule.\n\n"
        self.pilot(STUB_PARENT=mine)
        self.ok("run", self.p("a-base"), self.p("o.json"), *ONE_RUN, STUB_SEEN=self.p("seen"), STUB_PARENT=mine)
        sent = read(self.p("seen/evals/c1/prompt.md"))
        self.assertIn(read(self.p("base.md")).strip(), sent)
        self.assertIn("Follow these.", sent)
        self.assertNotIn("My own rule", sent)

    def test_rules_of_other_folders_after_the_arm_s_refused(self):
        self.build("a-base")
        self.pilot()
        r = self.refused("run", self.p("a-base"), self.p("o.json"), *ONE_RUN,
                         STUB_AFTER="\n\nContents of /home/me/CLAUDE.local.md:\n\n- My own rule.")
        self.assertIn("also loads", r.stderr)
        self.assertEqual(self.claude_calls(), [])

    def test_delivery_check_leaves_nothing_of_its_own(self):
        self.build("a-base")
        self.pilot()
        os.makedirs(self.p("reports"))
        runs = glob.glob(self.p("traces/a-base/*-run"))
        before = set(os.listdir(self.tmp))
        self.refused("run", self.p("a-base"), self.p("o.json"), *ONE_RUN, "--output-dir", self.p("reports"), STUB_SENT="cut")
        self.assertEqual(os.listdir(self.p("reports")), [])
        self.assertEqual(glob.glob(self.p("traces/a-base/*-run")), runs)
        self.assertEqual(set(os.listdir(self.tmp)), before)

    def test_linked_case_never_written_in_the_arm(self):
        self.build("a-base")
        os.symlink(self.t, self.p("linked"))
        shutil.move(self.p("a-base/evals/c1"), self.p("a-base/c1"))
        os.symlink(os.path.realpath(self.p("a-base/c1")), self.p("a-base/evals/c1"))
        self.cli("preflight", self.p("linked/a-base"), "c1")
        self.assertNotIn("Contents of", read(self.p("a-base/c1/prompt.md")))

    def test_two_cases_of_the_same_name(self):
        self.build("a-base")
        for d in ("twin", "other"):
            shutil.copytree(self.p("evals/c1"), self.p(f"a-base/evals/{d}"))
            write(self.p(f"a-base/evals/{d}/case.yaml"), 'name: "twin"\n')
        self.pilot()
        r = self.cli("run", self.p("a-base"), self.p("o.json"), "--max-cost-usd", "1", "--runs", "1", "--expect-runs", "2",
                     "--case", "twin")
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(len([c for c in self.claude_calls() if "--json" in c]), 1)

    def test_run_checks_what_the_agent_receives(self):
        self.build("a-base")
        self.pilot()
        r = self.refused("run", self.p("a-base"), self.p("o.json"), *ONE_RUN, STUB_SENT="cut")
        self.assertIn("not whole", r.stderr)
        self.assertEqual(self.claude_calls(), [])

    def test_arm_that_shows_its_claude_md_by_a_hook_refused(self):
        self.build("a-base")
        write(self.p("a-base/hooks/claude-md.txt"), "- Be brief.\n")
        os.remove(self.p("a-base/claude-md.txt"))
        for cmd in (("preflight", self.p("a-base"), "c1"), ("run", self.p("a-base"), self.p("o.json"), *ONE_RUN)):
            self.assertIn("Build the arm again", self.refused(*cmd).stderr)
        self.assertEqual(self.claude_calls(), [])

    def test_no_plugin_arm_refused_with_a_claude_md(self):
        self.build("a-base")
        r = self.refused("run", self.p("a-base"), self.p("o.json"), "--max-cost-usd", "1", "--runs", "1",
                         "--expect-runs", "2", "--ablation", "with-without")
        self.assertIn("would receive the CLAUDE.md too", r.stderr)

    def test_links_of_the_arm_survive_the_launch(self):
        write(self.p("shared.md"), "outside")
        self.build("a-base")
        write(self.p("a-base/common/SKILL.md"), "---\nname: gamma\n---\nG\n")
        os.makedirs(self.p("a-base/skills/gamma"))
        os.symlink("../../common/SKILL.md", self.p("a-base/skills/gamma/SKILL.md"))
        os.symlink("../../../shared.md", self.p("a-base/skills/gamma/note.md"))
        write(self.p("a-base/evals/c2/case.yaml"), 'name: "c2"\n')
        os.symlink("../c1/prompt.md", self.p("a-base/evals/c2/prompt.md"))
        os.symlink(self.p("a-base/evals/c1"), self.p("a-base/evals/again"))  # the same case
        os.symlink("..", self.p("a-base/evals/up"))
        self.pilot()
        self.ok("run", self.p("a-base"), self.p("o.json"), "--max-cost-usd", "1", "--runs", "1", "--expect-runs", "1",
                "--case", "c2", STUB_SEEN=self.p("seen"))
        # The stub copied the launched dir with its links followed.
        self.assertIn("name: gamma", read(self.p("seen/skills/gamma/SKILL.md")))
        self.assertEqual(read(self.p("seen/skills/gamma/note.md")), "outside")
        for case in ("c1", "c2", "again"):
            self.assertEqual(read(self.p(f"seen/evals/{case}/prompt.md")).count("Contents of"), 1, case)
        self.assertNotIn("RULES", read(self.p("a-base/evals/c1/prompt.md")))

    def test_case_linked_from_outside_the_arm_refused(self):
        self.build("a-base")
        shutil.copytree(self.p("evals/c1"), self.p("elsewhere/c3"))
        write(self.p("elsewhere/c3/case.yaml"), 'name: "c3"\n')
        os.symlink(self.p("elsewhere/c3"), self.p("a-base/evals/c3"))
        r = self.refused("preflight", self.p("a-base"), "c3")
        self.assertIn("outside the arm", r.stderr)
        self.assertEqual([c for c in self.claude_calls() if "--json" in c], [])  # nothing paid
        self.assertNotIn("RULES", read(self.p("elsewhere/c3/prompt.md")))

    # traces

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

    def test_run_equals_flags(self):
        self.build("a-base")
        self.without_claude_md()
        self.ok("run", self.p("a-base"), self.p("o.json"), "--ablation=with-without",
                "--max-cost-usd=1", "--runs=2", "--expect-runs=4")
        (args,) = self.claude_calls()
        self.assertNotIn("--ablation", args)
        self.assertIn("--ablation=with-without", args)
        self.assertFalse(any("--expect-runs" in a for a in args), args)

    def test_run_keeps_non_eval_dir(self):
        self.build("a-base")
        self.pilot()
        self.ok("run", self.p("a-base"), self.p("o.json"), *ONE_RUN, STUB_PREFIX="keep-")
        (kept,) = os.listdir(self.tmp)
        self.assertTrue(kept.startswith("keep-"))

    def three_cases(self):
        for name in ("top-one", "top-two"):
            write(self.p(f"evals/{name}/case.yaml"), f"name: {name}\n")
        self.build("a-base")

    def run_arm(self, *flags, **env):
        return self.cli("run", self.p("a-base"), self.p("o.json"), "--max-cost-usd", "1", *flags, **env)

    def assert_refused_free(self, r, *texts):
        self.assertNotEqual(r.returncode, 0, r.stdout)
        for text in texts:
            self.assertIn(text, r.stderr)
        self.assertFalse(any(self.p("o.json") in c for c in self.claude_calls()))
        self.assertFalse(os.path.exists(self.p("o.json")))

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

    # pilot receipt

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

    def test_run_keeps_traces_when_a_grader_is_odd(self):
        self.build("a-base")
        self.pilot()
        r = self.run_arm("--runs", "1", "--expect-runs", "1", STUB_GRADERS=json.dumps([{"name": "g0", "explanation": ["?"]}]))
        row = json.loads(read(self.p("o.runs.jsonl")))
        self.assertTrue(os.path.exists(row["trace"]))
        self.assertIn("not summarised", r.stderr)

    def test_run_counts_errored_runs_beside_the_judge_fails(self):
        self.build("a-base")
        self.pilot()
        r = self.run_arm("--runs", "1", "--expect-runs", "1", STUB_ERROR="boom")
        self.assertIn("no FAIL from the judge (1 run with an error, see `compare`)", r.stdout)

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

    def test_claude_version_survives_a_missing_or_stuck_claude(self):
        for error in (FileNotFoundError(), subprocess.TimeoutExpired("claude", 30)):
            with mock.patch.object(subprocess, "run", side_effect=error):
                self.assertIsNone(claude_process.claude_version())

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

    def test_run_without_result_keeps_traces(self):
        self.build("a-base")
        self.pilot()
        r = self.run_arm("--runs", "1", "--expect-runs", "1", STUB_DIE="1")
        self.assertEqual(r.returncode, 137, r.stderr)
        self.assertIn("no result file", r.stderr)
        self.assertNotIn("The result is kept", r.stderr)
        (trace,) = glob.glob(self.p("traces/a-base/*-run/no-result/*/trace.jsonl"))
        self.assertEqual(read(os.path.join(os.path.dirname(trace), "files/report.md")), "made by the run")

    def terminate(self, *args, **env):
        """SIGTERM the CLI once its stub has written a trace: (exit code, stderr)."""
        p = subprocess.Popen([sys.executable, CLI, *args], env=dict(self.env, **env), stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, text=True, stdin=subprocess.DEVNULL)
        for _ in range(200):
            if any(os.path.getsize(t) for t in glob.glob(os.path.join(self.tmp, "*/out/trace.jsonl"))):
                break
            time.sleep(0.05)
        time.sleep(0.3)  # the stub sets its handler after the trace
        p.terminate()
        _, err = p.communicate(timeout=20)
        return p.returncode, err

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

    # compare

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

    def test_skill_md_test_command_from_repo_root(self):
        root = os.path.abspath(os.path.join(HERE, *[".."] * 5))
        rel = os.path.relpath(HERE, root)
        skill = read(os.path.join(HERE, "..", "SKILL.md"))
        self.assertIn(f"python3 -m unittest discover -s {rel}", " ".join(skill.split()))
        self.assertTrue(os.path.isdir(os.path.join(root, ".git")) or os.path.isfile(
            os.path.join(root, "README.md")), root)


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
        rc, err = AbTest.terminate(self, "preflight", self.arm, "c1", STUB_EVENTS=self.events(), STUB_DIE="wait")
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
        rc, err = AbTest.terminate(self, "preflight", self.arm, "c1", STUB_EVENTS=self.events(),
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
        rendered, check = self.dry_runs()
        self.assertEqual(rendered["args"][0], "-p")
        self.assertEqual(os.path.basename(check["args"][2]), "a-base")
        self.assertIn("m", check["args"])

    def test_delivery_check_has_no_credential(self):
        r = self.preflight(ANTHROPIC_AUTH_TOKEN="SECRET", CLAUDE_CODE_OAUTH_TOKEN="SECRET",
                           CLAUDE_CODE_USE_BEDROCK="1", HOME=self.p("home"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(len(self.dry_runs()), 2)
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


# A stand-in for Betterleaks: logs its arguments and environment, writes FAKE_REPORT if
# set, and exits FAKE_RC.
FAKE_SCANNER = r"""#!PYTHON
import json, os, sys
with open(os.environ["FAKE_LOG"], "w") as f:
    json.dump({"args": sys.argv[1:], "env": sorted(os.environ)}, f)
if os.environ.get("FAKE_REPORT"):
    with open(sys.argv[sys.argv.index("-o") + 1], "w") as f:
        f.write(os.environ["FAKE_REPORT"])
print("fake: went wrong", file=sys.stderr)
sys.exit(int(os.environ.get("FAKE_RC", "0")))
""".replace("PYTHON", sys.executable)


class ScanRefusalTest(Base):
    """What `scan`, `preflight` and `run` say when Betterleaks is missing or fails."""

    def setUp(self):
        super().setUp()
        self.env["PATH"] = self.bin
        self.env["FAKE_LOG"] = self.p("scanner.log")
        write(self.p("kept/trace.jsonl"), "{}\n")

    def fake_scanner(self):
        write(os.path.join(self.bin, "betterleaks"), FAKE_SCANNER)
        os.chmod(os.path.join(self.bin, "betterleaks"), 0o755)

    def test_scan_refuses_without_scanner(self):
        r = self.refused("scan", self.p("kept"))
        self.assertIn("NOT checked for secrets", r.stderr)
        self.assertIn("pip install betterleaks-cli", r.stderr)

    def test_scan_refuses_a_missing_dir(self):
        self.fake_scanner()
        self.assertIn("no such", self.refused("scan", self.p("absent")).stderr)
        self.assertFalse(os.path.exists(self.p("scanner.log")))

    def test_scan_never_reads_a_failed_scan_as_clean(self):
        self.fake_scanner()
        incomplete = json.dumps({"findings": [], "scan": {"state": "incomplete"}})
        for report in ("", "{", "[]", "{}", incomplete):
            for rc in ("0", "1", "2"):
                r = self.refused("scan", self.p("kept"), FAKE_REPORT=report, FAKE_RC=rc)
                self.assertIn("NOT checked for secrets", r.stderr, (report, rc))
                self.assertIn(f"exit {rc}", r.stderr)
                self.assertNotIn("went wrong", r.stderr)  # its message could quote a value
                self.assertNotIn("Traceback", r.stderr)

    def test_scan_refuses_what_it_cannot_read(self):
        self.fake_scanner()
        done = json.dumps({"findings": [], "scan": {"state": "complete"}})
        write(self.p("kept/files/a.txt"), "x")
        with mock.patch.dict(os.environ, dict(self.env, FAKE_REPORT=done)):
            self.assertEqual(secret_scan.find_secrets([self.p("kept")]), [])
            with mock.patch.object(os, "access", lambda p, mode: not p.endswith("a.txt")):
                self.assertRaisesRegex(ValueError, "a.txt", secret_scan.find_secrets, [self.p("kept")])
            write(self.p("kept/files/dot-git/objects/pack/p.pack"), "not a pack")
            self.assertRaisesRegex(ValueError, "p.pack", secret_scan.find_secrets, [self.p("kept")])

    def test_scan_never_sends_a_secret_out(self):
        self.fake_scanner()
        done = json.dumps({"findings": [], "scan": {"state": "complete"}})
        self.ok("scan", self.p("kept"), FAKE_REPORT=done, BETTERLEAKS_VALIDATE="true",
                BETTERLEAKS_ANALYZE="true", BETTERLEAKS_CONFIG="/x")
        call = json.loads(read(self.p("scanner.log")))
        for flag in ("--validate=false", "--analyze=false", "--redact", "--no-allow-signatures"):
            self.assertIn(flag, call["args"])
        self.assertEqual([n for n in call["env"] if n.startswith("BETTERLEAKS")], [])

    def test_missing_scanner_is_said_before_paying_and_stops_nothing(self):
        self.build("a-base")
        said = self.pilot().stderr
        self.assertIn("pip install betterleaks-cli", said)
        r = self.ok("run", self.p("a-base"), self.p("o.json"), *ONE_RUN)
        self.assertIn("NOT checked for secrets", r.stderr)

    def test_failed_scanner_does_not_lose_the_run(self):
        self.build("a-base")
        self.fake_scanner()
        self.pilot(FAKE_RC="2")
        r = self.ok("run", self.p("a-base"), self.p("o.json"), *ONE_RUN, FAKE_RC="2")
        self.assertIn("NOT checked for secrets", r.stderr)
        self.assertTrue(os.path.exists(self.p("o.runs.jsonl")))


# In CI a missing scanner must fail, not skip.
@unittest.skipUnless(shutil.which("betterleaks") or os.environ.get("CI"), "betterleaks not installed")
class ScanTest(Base):
    """`scan` with the real Betterleaks, on made-up secrets."""

    TOKEN = "ghp_" + "a8Kd03Lq9ZxT5vB1nM7cR2wY6uJ4hGfE0sPi"
    PASSWORD = "Marseille42!"

    def trace(self, rel, *contents):
        write(self.p(rel), "".join(json.dumps({"type": "user", "message": {"content": [
            {"type": "tool_result", "content": c}]}}) + "\n" for c in contents))

    def found(self, target="kept", *secrets):
        """Output of a scan that must find something and print none of the values."""
        r = self.refused("scan", self.p(target))
        said = r.stdout + r.stderr
        for s in secrets or (self.TOKEN, self.PASSWORD):
            self.assertNotIn(s, said)
        self.assertIn("possible secret", said)
        self.assertNotIn("NOT checked", said)
        return said

    def test_clean_dir(self):
        self.trace("kept/trace.jsonl", "nothing here")
        self.assertIn("no secret found", self.ok("scan", self.p("kept")).stdout)

    def test_secret_in_a_trace(self):
        self.trace("kept/c1/trace.jsonl", "hello", f"token = {self.TOKEN}")
        said = self.found()
        self.assertIn(self.p("kept/c1/trace.jsonl") + ":2", said)
        self.assertIn("replace it", said)

    def test_secret_in_a_kept_file(self):
        write(self.p("kept/files/config.py"), f"# app\ntoken = '{self.TOKEN}'\n")
        write(self.p("kept/files/.gitignore"), "config.py\n")
        self.assertIn(self.p("kept/files/config.py") + ":2", self.found())

    def test_password_behind_escaped_quotes(self):
        self.trace("kept/trace.jsonl", f'1\tdb_password = "{self.PASSWORD}"\n2\tend')
        self.assertIn(self.p("kept/trace.jsonl") + ":1", self.found())

    def test_secret_in_a_pilot_result(self):
        write(self.p("kept/pilot.json"), json.dumps({"cases": [{"evidence": f'password = "{self.PASSWORD}"'}]}, indent=1))
        self.assertIn(self.p("kept/pilot.json"), self.found())

    def test_secret_in_a_line_cut_short(self):
        write(self.p("kept/trace.jsonl"), '{}\n{"content": "token = ' + self.TOKEN)
        self.assertIn(self.p("kept/trace.jsonl") + ":2", self.found())

    def test_commands_and_printed_environment(self):
        for i, text in enumerate((f"deploy --password {self.PASSWORD}", f"HOME=/root\nAPP_SECRET={self.PASSWORD}",
                                  f"> Authorization: Bearer {self.PASSWORD}", f"curl -u me:{self.PASSWORD} https://a.io")):
            self.trace(f"k{i}/trace.jsonl", text)
            self.found(f"k{i}")

    def test_one_value_in_many_runs_is_one_alert(self):
        for i in range(6):
            self.trace(f"kept/with-{i}/trace.jsonl", f"token = {self.TOKEN}", f"again {self.TOKEN}")
        said = self.found()
        self.assertIn("1 possible secret", said)
        self.assertEqual(said.count("trace.jsonl:"), 3)
        self.assertIn("9 more", said)

    def test_value_read_raw_and_as_text_is_one_alert(self):
        self.trace("kept/trace.jsonl", "HOME=/root\nDB_PASSWORD=3e91ab07cd5f42688b1da0c97e6f5324\n"
                   "ftp_proxy=socks5h://localhost:1080\nPROXY_TYPE=http\nPROXY_PORT=3128\nRESOLVES_HOSTS=true")
        self.assertIn("1 possible secret ", self.found("kept", "3e91ab07"))

    def test_secret_left_in_git_history(self):
        shutil.copytree(self.git_repo(f"token = '{self.TOKEN}'\n"), self.p("kept/files/dot-git"))
        self.assertIn("dot-git", self.found())

    def test_secret_left_in_packed_git_history(self):
        git = self.git_repo(f"token = '{self.TOKEN}'\n")
        subprocess.run(["git", "-C", os.path.dirname(git), "gc", "-q"], check=True, capture_output=True)
        shutil.copytree(git, self.p("kept/files/dot-git"))
        self.assertIn(".pack", self.found())

    def test_history_of_the_traces_repository_is_left_out(self):
        git = self.git_repo(f"token = '{self.TOKEN}'\n")
        shutil.copytree(git, self.p("kept/.git"))
        self.ok("scan", self.p("kept"))
        subprocess.run(["git", "-C", self.p("repo"), "gc", "-q"], check=True, capture_output=True)
        shutil.rmtree(self.p("kept/.git"))
        shutil.copytree(git, self.p("kept/.git"))
        self.ok("scan", self.p("kept"))

    def test_symlink_given_as_dir(self):
        write(self.p("real/a.py"), f"token = '{self.TOKEN}'\n")
        os.symlink(self.p("real"), self.p("kept"))
        self.found()

    def test_json_in_odd_shapes(self):
        said = f'password = "{self.PASSWORD}"'
        for i, (name, text) in enumerate((
                ("bom.json", "\ufeff" + json.dumps({"c": said})),
                ("two.json", json.dumps({"c": said}) + "\n" + json.dumps({"c": "x"})),
                ("nested.jsonl", json.dumps({"c": json.dumps({"stdout": said})})),
                ("list.json", json.dumps({"password": [self.PASSWORD]})),
                ("env.json", json.dumps({"env": {"APP_SECRET": self.PASSWORD}})))):
            with self.subTest(name):
                write(self.p(f"j{i}/{name}"), text)
                self.found(f"j{i}")

    def test_secret_used_as_a_key_beside_another(self):
        write(self.p("kept/trace.jsonl"), json.dumps({"a": f'DB_PASSWORD="{self.PASSWORD}"', self.TOKEN: 3}) + "\n")
        self.assertIn("2 possible secrets", self.found())

    def test_filter_drops_only_whole_placeholders(self):
        for i, value in enumerate(("my-Str0ngPass99", "example.Str0ng99")):
            write(self.p(f"f{i}/a.txt"), f'password = "{value}"\n')
            self.found(f"f{i}", value)

    def git_repo(self, text):
        """The .git of a repository whose only commit holds `text`."""
        repo = self.p("repo")
        write(os.path.join(repo, "s.py"), text)
        for cmd in (["init", "-q"], ["add", "s.py"], ["-c", "user.name=a", "-c", "user.email=a@a", "commit", "-qm", "x"]):
            subprocess.run(["git", "-C", repo, *cmd], check=True, capture_output=True)
        return os.path.join(repo, ".git")

    def test_ids_and_placeholders_are_not_alerts(self):
        write(self.p("kept/trace.jsonl"), json.dumps({"api_message_id": "msg_01XFDUDYJgAACzvnptvVoYEL"}) + "\n")
        self.trace("kept/b/trace.jsonl", "GH_TOKEN=proxy-injected\nDB_PASSWORD=$PASS_FROM_VAULT")
        self.ok("scan", self.p("kept"))

    def test_allow_marker_hides_nothing(self):
        write(self.p("kept/files/a.py"), f"t = '{self.TOKEN}'  # gitleaks:allow betterleaks:allow\n")
        self.found()

    def test_run_and_preflight_scan_what_they_keep(self):
        self.build("a-base")
        self.pilot()
        write(self.p("ev.jsonl"), json.dumps({"subtype": "init", "cwd": "@ROOT@/home/cwd"}) + "\n"
              + json.dumps({"type": "result", "result": f"token = {self.TOKEN}"}) + "\n")
        r = self.ok("run", self.p("a-base"), self.p("o.json"), *ONE_RUN, STUB_EVENTS=self.p("ev.jsonl"))
        self.assertIn(os.path.join(self.kept("run"), "trace.jsonl") + ":2", r.stderr)
        self.assertNotIn(self.TOKEN, r.stderr)
        # Refused for another reason: its kept trace is scanned all the same.
        r = self.refused("preflight", self.p("a-base"), "c1", STUB_EVENTS=self.p("ev.jsonl"))
        self.assertIn("1 possible secret", r.stderr)


class CaseCountTest(unittest.TestCase):
    """Which cases `claude plugin eval` 2.1.357 loads, seen with $0 loads."""

    def setUp(self):
        self.arm = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.arm, True)

    def case(self, rel, yaml=None, prompt=None):
        if yaml is not None:
            write(os.path.join(self.arm, rel, "case.yaml"), yaml)
        if prompt is not None:
            write(os.path.join(self.arm, rel, "prompt.md"), prompt)

    def names(self):
        return sorted(cases.case_names(self.arm))

    def test_every_evals_dir_at_any_depth(self):
        for i, d in enumerate(("evals/a", "evals/group/deep/b", "evals/.hidden/c", "skills/s/evals/d",
                               "skills/s/references/evals/e", "other/evals/f")):
            self.case(d, f"name: n{i}\n")
        self.assertEqual(self.names(), [f"n{i}" for i in range(6)])

    def test_dirs_plugin_eval_skips(self):
        self.case("evals/a", "name: a\n")
        for d in ("evals/results/r", "evals/g/results/r", "evals/node_modules/n", "evals/mocks/m",
                  "skills/s/.git/evals/g", "node_modules/p/evals/x", "skills/s/not-evals/c",
                  "evals/a/files/evals/in-case", "evals/a/inner"):
            self.case(d, "name: skipped\n")
        self.assertEqual(self.names(), ["a"])

    def test_name_sources(self):
        self.case("evals/yaml", 'name: "quoted name"  # c\n')
        self.case("evals/single", "schema_version: '1.0'\nname: 'it'\n")
        self.case("evals/from-dir", prompt="hi\n")
        self.case("evals/front", prompt="---\r\nname: front-name\r\nruns: 2\r\n---\r\nname: body\r\n")
        self.case("evals/both", "name: yaml-name\n", "---\nname: prompt-name\n---\nhi\n")
        self.case("evals/both-yaml", "name: only-yaml\n", "hi\n")
        self.assertEqual(self.names(), ["from-dir", "front-name", "it", "only-yaml", "prompt-name",
                                        "quoted name"])

    def test_unreadable_name_refused(self):
        for text in ("schema_version: '1.0'\n", "name: >-\n  folded\n", "name: ab\n  cd\n",
                     'name: "a\\tb"\n', "name: {a: b}\n", "name:\n"):
            self.case("evals/x", text)
            with self.assertRaises(SystemExit, msg=text) as e:
                self.names()
            self.assertIn("evals/x", str(e.exception))

    def test_links_followed_once(self):
        ext = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, ext, True)
        write(os.path.join(ext, "evals", "l", "case.yaml"), "name: linked\n")
        os.makedirs(os.path.join(self.arm, "skills"))
        os.symlink(ext, os.path.join(self.arm, "skills", "one"))
        os.symlink(ext, os.path.join(self.arm, "skills", "two"))
        self.case("evals/a", "name: a\n")
        os.symlink("a", os.path.join(self.arm, "evals", "again"))
        os.symlink(".", os.path.join(self.arm, "evals", "loop"))
        self.assertEqual(self.names(), ["a", "linked"])

    def test_glob(self):
        for glob, name, want in (("top-*", "top-one", True), ("top-?ne", "top-one", True),
                                 ("*", "grp/x", True), ("top", "top-one", False),
                                 ("{a,b}", "a", False), ("[ab]", "a", False), ("a[1]", "a[1]", True),
                                 ("A", "a", False), ("", "a", True)):
            self.assertEqual(cases.case_matches(glob, name), want, (glob, name))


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

    def move_tmpdir(self, tmpdir, **env):
        """move_tmpdir() in-process from TMPDIR=tmpdir; returns the TMPDIR it leaves."""
        saved = dict(os.environ)
        self.addCleanup(lambda: (os.environ.clear(), os.environ.update(saved),
                                 setattr(tempfile, "tempdir", None)))
        os.environ.pop("AB_TEST_INSTRUCTIONS_TMPDIR", None)
        os.environ.update(TMPDIR=tmpdir, **env)
        tempfile.tempdir = None
        temp_dirs.move_tmpdir()
        self.assertEqual(tempfile.gettempdir(), os.environ["TMPDIR"])
        return os.environ["TMPDIR"]

    def test_move_tmpdir_leaves_tmp(self):
        # Under /tmp: the sandbox's //tmp write deny would make the run read-only.
        t = tempfile.mkdtemp(dir="/tmp")
        self.addCleanup(shutil.rmtree, t, True)
        moved = self.move_tmpdir(t, XDG_CACHE_HOME=os.path.join(t, "cache"))
        self.assertEqual(moved, os.path.realpath(os.path.join(t, "cache", "claude-eval-tmp")))
        self.assertTrue(os.path.isdir(moved))
        self.assertEqual(self.move_tmpdir(t, AB_TEST_INSTRUCTIONS_TMPDIR=os.path.join(t, "x")),
                         os.path.realpath(os.path.join(t, "x")))

    def test_move_tmpdir_keeps_tmpdir_outside_tmp(self):
        here = os.path.realpath(HERE)
        self.assertEqual(self.move_tmpdir(here), here)

    def test_remove_kept_only_eval_dirs_in_tempdir(self):
        tmp = tempfile.gettempdir()
        eval_dir = tempfile.mkdtemp(prefix="claude-eval-")
        nested = tempfile.mkdtemp()
        inner = os.path.join(nested, "claude-eval-x")
        other = tempfile.mkdtemp(prefix="keep-")
        os.makedirs(inner)
        os.makedirs(os.path.join(eval_dir, "ro"))
        write(os.path.join(eval_dir, "ro", "f"), "x")
        os.chmod(os.path.join(eval_dir, "ro"), 0o500)  # read-only tree still removed
        self.addCleanup(shutil.rmtree, nested, True)
        self.addCleanup(shutil.rmtree, other, True)
        self.assertTrue(temp_dirs.remove_kept(os.path.join(tmp, os.path.basename(eval_dir))))
        self.assertFalse(os.path.exists(eval_dir))
        self.assertFalse(temp_dirs.remove_kept(inner))
        self.assertFalse(temp_dirs.remove_kept(other))
        self.assertTrue(os.path.isdir(inner) and os.path.isdir(other))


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


if __name__ == "__main__":
    unittest.main()
