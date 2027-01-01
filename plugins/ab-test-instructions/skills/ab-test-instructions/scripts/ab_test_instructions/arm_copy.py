"""The copy of an arm made for one launch, where its CLAUDE.md comes before the request of each case."""
import contextlib
import os
import shutil
import signal
import sys
import tempfile

from .arm import CLAUDE_MD, arm_name, has_claude_md
from .cases import find_cases, read_text, split_prompt
from .claude_md import check_received, render_claude_md
from .errors import die
from .paths import under


def copy_arm(arm, copy):
    """Copy the arm without its CLAUDE.md and past reports. Links stay links: one that stays in
    the arm points into the copy, another to its target."""
    top = os.path.realpath(arm)
    left_out = {top: {CLAUDE_MD, ".git"}, os.path.join(top, "evals"): {"results"}}
    shutil.copytree(top, copy, symlinks=True, ignore=lambda d, names: left_out.get(d, set()) & set(names))
    for d, dirs, names in os.walk(copy):
        home = os.path.normpath(os.path.join(top, os.path.relpath(d, copy)))
        for path in [os.path.join(d, n) for n in dirs + names]:
            if not os.path.islink(path):
                continue
            target = os.path.normpath(os.path.join(home, os.readlink(path)))
            os.remove(path)
            os.symlink(os.path.relpath(target, home) if under(target, top) else target, path)


@contextlib.contextmanager
def ready_arm(cmd, arm, case, flags):
    """The plugin dir to launch: the arm itself, or, when it has a CLAUDE.md, a copy of the same name
    where the text comes before each request, once a dry run of `case` showed that the agent gets it."""
    if not has_claude_md(arm):
        yield arm
        return
    # Until `launch` sets its own: leave no temp dir nor process.
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    block = render_claude_md(cmd, arm)
    with tempfile.TemporaryDirectory(prefix="arm-") as tmp:
        copy = os.path.join(tmp, arm_name(arm))
        copy_arm(arm, copy)
        for name, d in find_cases(copy):
            if not under(os.path.realpath(d), os.path.realpath(copy)):
                die(cmd, f"case {name} is a link to a folder outside the arm, where the CLAUDE.md cannot be added: copy it in")
        prompts = [os.path.join(d, "prompt.md") for _, d in find_cases(copy)]
        # All read before any is written: one may be a link to another.
        texts = {p: split_prompt(read_text(p)) for p in prompts if os.path.isfile(p)}
        for prompt, (head, request) in texts.items():
            os.remove(prompt)
            with open(prompt, "w", encoding="utf-8", errors="surrogateescape") as f:
                f.write(f"{head}\n{block}\n\n{request.lstrip()}")
        check_received(cmd, arm, copy, block, case, flags)
        yield copy


def keep_reports(cmd, arm, sent):
    """Reports that plugin eval left in a launched copy go to the arm."""
    results = os.path.join(sent, "evals", "results")
    if sent == arm or not os.path.isdir(results):
        return
    try:
        shutil.copytree(results, os.path.join(arm, "evals", "results"), symlinks=True, dirs_exist_ok=True)
    except (OSError, shutil.Error) as e:  # the paid run's result must stay usable
        print(f"ab-test-instructions {cmd}: WARNING reports of plugin eval not kept: {e}", file=sys.stderr)
