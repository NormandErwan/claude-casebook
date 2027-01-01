"""The command line of ab-test-instructions.py."""
import os

from cli_testcase import Base, HERE, read


class CliTest(Base):
    """The command line itself."""

    def test_help(self):
        for args in (["-h"], ["build", "--help"], ["run", "x", "y", "-h"]):
            r = self.cli(*args)
            self.assertEqual(r.returncode, 0, args)
            self.assertIn("usage:", r.stdout)
        self.assertEqual(self.claude_calls(), [])

    def test_skill_md_test_command_from_repo_root(self):
        root = os.path.abspath(os.path.join(HERE, *[".."] * 5))
        rel = os.path.relpath(HERE, root)
        skill = read(os.path.join(HERE, "..", "SKILL.md"))
        self.assertIn(f"python3 -m unittest discover -s {rel}", " ".join(skill.split()))
        self.assertTrue(os.path.isdir(os.path.join(root, ".git")) or os.path.isfile(
            os.path.join(root, "README.md")), root)
