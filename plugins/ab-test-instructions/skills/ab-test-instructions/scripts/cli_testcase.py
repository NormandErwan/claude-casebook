"""What the tests of ab-test-instructions.py share: a stub of `claude`, and a folder of files to test with.

No test calls a model."""
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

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
# (STUB_SENT). STUB_GIT: the git status it sends before the prompt, where @CASE@ is the case, unless the variable that
# removes it is set; STUB_GIT_TITLE: another title for it; STUB_SENT "status kept" sends it all the same. STUB_SEEN: the plugin dir of a launch is copied there. STUB_REPORT: a report it leaves in that dir.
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
    case = [a[i + 1] for i, x in enumerate(a) if x == "--case"][-1]  # the last one wins
    with open(os.path.join(a[2], "evals", case, "prompt.md")) as f:
        text = f.read()
    mode = e.get("STUB_SENT")
    status = ""
    if e.get("STUB_GIT") and (mode == "status kept" or e.get("CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS", "0") != "1"):
        status = "<system-reminder>\nContext:\n" + e.get("STUB_GIT_TITLE", "# gitStatus") + "\n" + e["STUB_GIT"].replace("@CASE@", case) + "\n</system-reminder>\n"
    if "<system-reminder>" not in text:  # a case as written, sent to read its git status
        ask = text.split("---\n")[-1].strip()
        send([{"role": "user", "content": [{"type": "text", "text": t} for t in (status, ask) if t]}])
    text, end, ask = text.rpartition("</system-reminder>\n\n")
    text = text[text.index("<system-reminder>"):] + end
    tempfile.mkdtemp(prefix="claude-eval-")  # what plugin eval leaves, even without --keep-temp
    with open(os.path.join([a[i + 1] for i, x in enumerate(a) if x == "--output-dir"][-1], "report.html"), "w") as f:
        f.write("no model here")
    parts = [{"type": "text", "text": t} for t in (status, text[:60] if mode == "cut" else text, ask) if t]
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
    with open(e["STUB_LOG"] + ".git", "w") as f:
        f.write(e.get("CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS", "unset"))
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

    def run_arm(self, *flags, **env):
        return self.cli("run", self.p("a-base"), self.p("o.json"), "--max-cost-usd", "1", *flags, **env)

    def assert_refused_free(self, r, *texts):
        self.assertNotEqual(r.returncode, 0, r.stdout)
        for text in texts:
            self.assertIn(text, r.stderr)
        self.assertFalse(any(self.p("o.json") in c for c in self.claude_calls()))
        self.assertFalse(os.path.exists(self.p("o.json")))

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
