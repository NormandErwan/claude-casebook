"""Which cases an arm has."""
import os
import shutil
import tempfile
import unittest

from ab_test_instructions import cases
from cli_testcase import write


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
