"""The git status that Claude Code shows the agent, put after the CLAUDE.md as with a real one.

Claude Code sends: a real CLAUDE.md, the git status, the request. A text put in the request comes after the
git status, and the agent then followed one vague rule less often: 22 runs of 40 against 34."""
import contextlib
import os
import sys

from .flags import grants_bash

# Documented: removes the git status, and Claude Code's own rules on commits, which it sends only with Bash.
NO_GIT = "CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS"
TITLE = "\n# gitStatus\n"


def status_in(talk, request):
    """The blocks of a conversation that hold the git status, the request left out."""
    return [text.strip() for _, text in talk if TITLE in text and text.strip() != request]


def removed_by_variable(kept, without):
    """The user's blocks of the conversation `kept` that `without`, the same with NO_GIT, lacks."""
    left = [text for role, text in without if role == "user"]
    return [text.strip() for role, text in kept if role == "user" and text not in left]


@contextlib.contextmanager
def moved_git_status(cmd, flags):
    """True when the launches made meanwhile send no git status of their own, so that a copy can follow the rules."""
    if grants_bash(flags):
        print(f"ab-test-instructions {cmd}: WARNING with Bash, the agent gets the git status before the CLAUDE.md, not after as "
              "with a real one: moving it would remove Claude Code's own rules on commits. A vague rule may be followed less "
              "often than in real use", file=sys.stderr)
        yield False
        return
    before = os.environ.get(NO_GIT)
    if (before or "").strip().lower() in ("1", "true", "yes", "on"):  # the user's choice, which holds for an arm without a CLAUDE.md too
        yield False
        return
    os.environ[NO_GIT] = "1"  # inherited by `claude plugin eval`
    try:
        yield True
    finally:
        if before is None:
            del os.environ[NO_GIT]
        else:
            os.environ[NO_GIT] = before
