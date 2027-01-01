"""The CLAUDE.md of an arm as the agent receives it: rendered like a real one, and checked."""
import os
import re
import shutil
import sys
import tempfile

from .arm import CLAUDE_MD, has_claude_md
from .cases import find_cases, read_text, split_prompt
from .claude_process import eval_cmd
from .dry_run import dry_run
from .errors import die
from .git_status import NO_GIT, TITLE, removed_by_variable, status_in


def imports(text):
    """The `@path` of a CLAUDE.md that Claude Code would replace by a file: not in code nor in a comment."""
    prose = re.sub(r"<!--.*?-->|^(```|~~~).*?^\1|(`+)[^`].*?\2", "", text, flags=re.S | re.M)
    return list(dict.fromkeys(re.findall(r"(?<!\S)@[\w~./-]*\w", prose)))


def check_requests(cmd, arm, picked):
    """Refuse a launched case whose request cannot follow a CLAUDE.md."""
    if os.path.isfile(os.path.join(arm, "hooks", CLAUDE_MD)):
        die(cmd, f"{arm}: its hook would show the CLAUDE.md after the request, and cut above 10,000 characters. "
                 "Build the arm again with `build`")
    if not has_claude_md(arm):
        return
    found = imports(read_text(os.path.join(arm, CLAUDE_MD)))
    if found:
        print(f"ab-test-instructions {cmd}: WARNING the CLAUDE.md holds {', '.join(found)}: if it imports a file, the agent "
              "does not receive its content. Put the content in the text given to `build`", file=sys.stderr)
    for case, d in find_cases(arm):
        if case not in picked:
            continue
        prompt = os.path.join(d, "prompt.md")
        request = split_prompt(read_text(prompt))[1].strip() if os.path.isfile(prompt) else ""
        if not request:
            die(cmd, f"case {case}: no request in prompt.md. Write it there, not in case.yaml: the CLAUDE.md goes before it")
        if request.startswith("/"):
            die(cmd, f"case {case}: its request starts with /, and after a CLAUDE.md Claude Code no longer reads it as a "
                     "command. Ask for the skill in a sentence")
        config = os.path.join(d, "case.yaml")
        if os.path.isfile(config) and re.search(r"^\s*history_file:", read_text(config), re.M):
            print(f"ab-test-instructions {cmd}: WARNING {case} resumes a conversation: the CLAUDE.md comes after it, "
                  "while Claude Code puts a real one before it", file=sys.stderr)


def render_claude_md(cmd, arm):
    """The arm's CLAUDE.md as Claude Code sends a real one: with its own sentence before, without
    the comments and frontmatter it strips. Claude Code also loads the CLAUDE.md and rules of
    every folder above, the user's own included, and puts them before this one: they are cut out."""
    with tempfile.TemporaryDirectory(prefix="claude-md-") as tmp:
        folder = os.path.realpath(tmp)
        shutil.copyfile(os.path.join(arm, CLAUDE_MD), os.path.join(folder, "CLAUDE.md"))
        talks, said = dry_run(["claude", "-p", "delivery check", "--strict-mcp-config"], cwd=folder)
        path = os.path.join(folder, "CLAUDE.md")
        found = next((text for t in talks for role, text in t if role == "user" and f"Contents of {path}" in text), None)
    if not talks:
        die(cmd, f"delivery check: `claude -p` sent no request. Its last lines:\n  {said}")
    if found is None:
        die(cmd, "delivery check: Claude Code loads nothing from this CLAUDE.md. Without any rule in it, build the arm without "
                 f"--claude-md; else {os.path.dirname(folder)} may be a session's scratchpad: set TMPDIR to another folder")
    intro = found[:found.index("Contents of ")]
    own = found[found.index(f"Contents of {path}"):].replace(path, "CLAUDE.md")
    others = [l for l in re.findall(r"^Contents of /.*", own, re.M) if l not in read_text(os.path.join(arm, CLAUDE_MD))]
    if others:
        die(cmd, f"delivery check: Claude Code also loads another file after the CLAUDE.md, which would enter the test: {others[0]}")
    return (intro + own).strip()


def dry_case(sent, case, flags, no_git):
    """`dry_run` of one case of the plugin dir `sent`; its report goes to a temp dir."""
    with tempfile.TemporaryDirectory(prefix="dry-report-") as report:
        # The last value of a flag wins: these override the caller's.
        return dry_run(eval_cmd(sent, flags, [
            "--case", case, "--runs", "1", "--max-cost-usd", "1", "--output-dir", report,
            "--report", os.path.join(report, "report.html")]), more_env={NO_GIT: "1"} if no_git else None)


def read_git_status(cmd, sent, case, d, flags):
    """The block of git status that Claude Code sends for the case in `d`, as written; None without a repository.
    Its commit ids are those of the dry run: a run that commits at another second has others."""
    request = split_prompt(read_text(os.path.join(d, "prompt.md")))[1].strip()
    found = []
    for no_git in (False, True):
        talks, said = dry_case(sent, case, flags, no_git)
        talk = next((t for t in talks if any(text.strip() == request for _, text in t)), None)
        if talk is None:
            die(cmd, f"delivery check: the run sent no request with the text of {case}. claude's last lines:\n  {said}")
        found.append(talk)
    removed = removed_by_variable(*found)
    if len(removed) > 1 or any(TITLE not in text for text in removed):
        die(cmd, f"delivery check: {NO_GIT} no longer removes the git status alone, or Claude Code words it in another way. "
                 "The agent would miss this text:\n  " + "\n  ".join(text[:200] for text in removed))
    return removed[0] if removed else None


def check_received(cmd, arm, sent, block, case, flags, moved):
    """Refuse a launch where the agent would not get the CLAUDE.md like a real one: whole, in a
    block of its own, in the user's message, before the request. Claude Code does this with a text
    between <system-reminder> tags, but does not document it: checked before each launch. `moved`: Claude Code
    was told to send no git status, and the one of the case, if any, ends `block`."""
    d = next(d for name, d in find_cases(arm) if name == case)
    request = split_prompt(read_text(os.path.join(d, "prompt.md")))[1].strip()
    talks, said = dry_case(sent, case, flags, no_git=moved)
    talk = next((t for t in talks if any(request in text for _, text in t)), None)
    if talk is None:
        die(cmd, f"delivery check: the run sent no request with the text of {case}. claude's last lines:\n  {said}")
    at = next((i for i, (_, text) in enumerate(talk) if text.strip() == block), None)
    why = None
    if at is None:
        why = "not whole, or not in a block of its own (does it contain a <system-reminder> or </system-reminder> tag?)"
    elif talk[at][0] != "user":
        why = f"in a {talk[at][0]} message, not the user's"
    elif at > max(i for i, (_, text) in enumerate(talk) if request in text and i != at):
        why = "after the request"
    if why:
        die(cmd, f"delivery check: the agent would receive the CLAUDE.md {why}. Claude Code gives a real one whole, "
                 "in the user's message, before the request")
    if moved and [t for t in status_in(talk, request) if t != block]:
        die(cmd, f"delivery check: Claude Code still sends its git status before the CLAUDE.md, although {NO_GIT} is set. "
                 "A real CLAUDE.md comes first: this version of Claude Code needs another way to move it")
    order = "then the git status, " if TITLE in block else ""
    print(f"ab-test-instructions {cmd}: ok   the agent receives the CLAUDE.md whole, {order}before the request "
          f"({len(block)} characters; delivery check)", flush=True)
