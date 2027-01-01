"""How a command stops on a mistake of its caller."""
import sys


class UsageError(Exception):
    """The command line has not the form that the usage text gives."""


def die(cmd, msg):
    sys.exit(f"ab-test-instructions {cmd}: {msg}")
