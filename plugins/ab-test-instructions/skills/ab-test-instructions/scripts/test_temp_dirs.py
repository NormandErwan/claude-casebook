"""The temp dirs of `claude plugin eval`."""
import os
import shutil
import tempfile
import unittest

from ab_test_instructions import temp_dirs
from cli_testcase import HERE, write


class TempDirsTest(unittest.TestCase):
    """The temp dirs of `claude plugin eval`."""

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
