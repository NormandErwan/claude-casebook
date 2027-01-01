"""The CLAUDE.md of an arm, from the arm to the agent."""
import glob
import os
import shutil

from cli_testcase import Base, ONE_RUN, read, write


class ClaudeMdTest(Base):
    """The CLAUDE.md of an arm, put before the request of each case by `run`."""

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

    def sent_with_git(self, *flags, cases=1, **env):
        """Output of a run whose cases hold a git repository. The dir it launched is copied to seen/."""
        r = self.cli("run", self.p("a-base"), self.p("o.json"), "--max-cost-usd", "1", "--runs", "1",
                     "--expect-runs", str(cases), *flags, STUB_SEEN=self.p("seen"), STUB_GIT="On main of @CASE@", **env)
        return r

    def test_git_status_moved_after_the_rules(self):
        self.build("a-base")
        write(self.p("a-base/evals/c2/case.yaml"), 'name: "c2"\n')
        write(self.p("a-base/evals/c2/prompt.md"), "Rename the column.\n")  # the same request, in another repository
        self.pilot()
        r = self.sent_with_git("--case", "c*", cases=2)
        self.assertTrue(os.path.isdir(self.p("seen")), r.stderr)
        for case in ("c1", "c2"):
            sent = read(self.p(f"seen/evals/{case}/prompt.md"))
            self.assertTrue(sent.endswith(f"- Be brief.\n</system-reminder>\n<system-reminder>\nContext:\n# gitStatus\nOn main of {case}\n"
                                          "</system-reminder>\n\nRename the column.\n"), sent)
        self.assertEqual(read(self.log + ".git"), "1")

    def test_case_without_git_has_no_status(self):
        self.build("a-base")
        self.pilot()
        self.ok("run", self.p("a-base"), self.p("o.json"), *ONE_RUN, STUB_SEEN=self.p("seen"))
        self.assertNotIn("gitStatus", read(self.p("seen/evals/c1/prompt.md")))

    def test_git_status_stays_with_bash(self):
        """The variable that removes it would also remove Claude Code's own rules on commits."""
        self.build("a-base")
        for tool in ("Bash", "Bash(git *)", "Read Bash", "Read,Bash(git log:*) Edit"):
            with self.subTest(tool):
                write(self.p("bin/bwrap"), "#!/bin/sh\n"), write(self.p("bin/socat"), "#!/bin/sh\n")
                for name in ("bwrap", "socat"):
                    os.chmod(self.p(f"bin/{name}"), 0o755)
                shutil.rmtree(self.p("seen"), True)
                self.pilot("--allow-tools", tool)
                r = self.sent_with_git("--allow-tools", tool)
                self.assertIn("git status before the CLAUDE.md", r.stderr)
                self.assertNotIn("gitStatus", read(self.p("seen/evals/c1/prompt.md")))
                self.assertEqual(read(self.log + ".git"), "unset")
                for left in ("o.json", "o.runs.jsonl"):
                    os.remove(self.p(left))

    def test_arm_without_claude_md_keeps_the_git_status_of_claude_code(self):
        self.build("a-base")
        self.without_claude_md()
        self.sent_with_git()
        self.assertEqual(read(self.log + ".git"), "unset")

    def test_git_status_sent_twice_refused(self):
        self.build("a-base")
        self.pilot()
        r = self.sent_with_git(STUB_SENT="status kept")
        self.assertIn("git status", r.stderr)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.claude_calls(), [])

    def test_git_status_that_claude_code_renamed_refused(self):
        """It would be removed, and no copy would replace it."""
        self.build("a-base")
        self.pilot()
        r = self.sent_with_git(STUB_GIT_TITLE="# repository")
        self.assertIn("no longer removes the git status alone", r.stderr)
        self.assertEqual(self.claude_calls(), [])

    def test_git_status_that_holds_the_request(self):
        self.build("a-base")
        self.pilot()
        r = self.cli("run", self.p("a-base"), self.p("o.json"), *ONE_RUN, STUB_SEEN=self.p("seen"), STUB_GIT="abc1234 Rename the column.")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("# gitStatus\nabc1234 Rename the column.", read(self.p("seen/evals/c1/prompt.md")))

    def test_cases_of_one_name_with_repositories_refused(self):
        self.build("a-base")
        for d in ("twin", "other"):
            shutil.copytree(self.p("evals/c1"), self.p(f"a-base/evals/{d}"))
            write(self.p(f"a-base/evals/{d}/case.yaml"), 'name: "twin"\n')
        self.pilot()
        r = self.sent_with_git("--case", "twin", cases=2)
        self.assertIn("two cases are named twin", r.stderr)
        self.assertEqual(self.claude_calls(), [])

    def test_variable_of_the_user(self):
        self.build("a-base")
        for value, moved in (("0", True), ("false", True), ("1", False), ("true", False)):
            with self.subTest(value):
                self.pilot()
                shutil.rmtree(self.p("seen"), True)
                self.sent_with_git(CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS=value)
                self.assertEqual("gitStatus" in read(self.p("seen/evals/c1/prompt.md")), moved)
                self.assertEqual(read(self.log + ".git"), "1" if moved else value)
                for left in ("o.json", "o.runs.jsonl"):
                    os.remove(self.p(left))
