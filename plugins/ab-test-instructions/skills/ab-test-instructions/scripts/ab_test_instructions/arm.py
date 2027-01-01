"""What an arm is: a plugin dir, whose CLAUDE.md is a text file of its own."""
import os

CLAUDE_MD = "claude-md.txt"  # in the arm; not CLAUDE.md, which plugin validation warns about


def arm_name(arm):
    """The arm's name, its directory's; `.` resolves too."""
    return os.path.basename(os.path.abspath(arm))


def has_claude_md(arm):
    return os.path.isfile(os.path.join(arm, CLAUDE_MD))
