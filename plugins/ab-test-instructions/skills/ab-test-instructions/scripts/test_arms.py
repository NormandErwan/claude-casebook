"""Making and comparing arms: edit, build, diff."""
import glob
import os
import shutil
import subprocess
import sys

from cli_testcase import Base, HERE, read, write


class ArmsTest(Base):
    """edit, build and diff."""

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

    def test_script_of_an_arm_leaves_it_unchanged(self):
        copy = self.p("scripts")  # as in an arm that holds this skill
        shutil.copytree(HERE, copy, ignore=shutil.ignore_patterns("__pycache__"))
        env = {k: v for k, v in self.env.items() if not k.startswith("PYTHON")}
        r = subprocess.run([sys.executable, os.path.join(copy, "ab-test-instructions.py"), "--help"], env=env, capture_output=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(glob.glob(os.path.join(copy, "**", "__pycache__"), recursive=True), [])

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
