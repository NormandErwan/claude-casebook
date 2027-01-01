"""scan, and the scan of what `preflight` and `run` keep."""
import json
import os
import shutil
import subprocess
import sys
import unittest
from unittest import mock

from ab_test_instructions import secret_scan
from cli_testcase import Base, ONE_RUN, read, write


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
