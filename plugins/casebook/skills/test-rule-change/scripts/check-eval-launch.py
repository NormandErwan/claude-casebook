#!/usr/bin/env python3
"""Block a paid `claude plugin eval` typed by hand. PreToolUse(Bash) hook, stdlib only.

Exit 2 blocks the command and sends stderr to Claude; exit 0 lets it through.

Why: typed by hand, the command skips the checks of test-rule-change.py (pilot,
announced number of runs, cost cap, TMPDIR, kept traces).

Free forms pass: --help, `init`, --max-cost-usd 0 (loads the cases, runs none).
`claude plugin validate` is another command.

Misses, by design (a reminder, not a security barrier): `bash -c "..."`, `eval`,
scripts, aliases, a heredoc fed to a shell, "$(...)" inside double quotes, `npx`,
and any tool other than Bash. Input it cannot read passes.
May block a mere mention in rare forms: two heredocs opened on one line, or a
quoted text spanning lines beside an unbalanced quote.

Test: test_check_eval_launch.py, beside this file.
"""
import json
import os
import re
import shlex
import sys

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "test-rule-change.py")
SEPARATORS = ";&|()`\n"
ASSIGNMENT = re.compile(r"[A-Za-z_]\w*=")
KEYWORDS = {"if", "then", "elif", "else", "while", "until", "do", "!", "{"}
WRAPPERS = {"timeout", "env", "nohup", "time", "nice", "command", "exec", "sudo", "setsid", "stdbuf", "xargs"}
HEREDOC = re.compile(r"(<<-?[ \t]*(['\"]?)([\w.-]+)\2[^\n]*\n)(?:.*?\n)??[ \t]*\3[ \t]*(?=\n|\Z)", re.S)


def simple_commands(text):
    """The word lists of a shell line's simple commands."""
    text = text.replace("\\\n", " ")
    text = HEREDOC.sub(r"\1", text)
    text = re.sub(r"(?m)^[ \t]*#.*$", "", text)
    text = re.sub(r"\d*>&\d|&>", " ", text)  # the & of a redirection separates nothing
    lexer = shlex.shlex(text, posix=True, punctuation_chars=SEPARATORS)
    lexer.whitespace, lexer.whitespace_split, lexer.commenters = " \t\r", True, ""
    try:
        words = list(lexer)
    except ValueError:  # unbalanced quote: ignore quotes
        words = re.findall(rf"[{re.escape(SEPARATORS)}]+|[^\s{re.escape(SEPARATORS)}]+", text)
    out = [[]]
    for w in words:
        if w and not w.strip(SEPARATORS):
            out.append([])
        else:
            out[-1].append(w)
    return out


def eval_args(words):
    """The arguments given to `claude plugin eval`, or None for another command."""
    is_claude = lambda w: os.path.basename(w) == "claude"
    i = 0
    while i < len(words) and (ASSIGNMENT.match(words[i]) or words[i] in KEYWORDS):
        i += 1
    if i < len(words) and os.path.basename(words[i]) in WRAPPERS:
        i = next((j for j in range(i, len(words)) if is_claude(words[j])), len(words))
    if i == len(words) or not is_claude(words[i]):
        return None
    for j in range(i + 1, len(words) - 1):
        if words[j] in ("plugin", "plugins") and words[j + 1] == "eval":
            return words[j + 2:]
    return None


def is_free(args):
    if args[:1] == ["init"] or "--help" in args or "-h" in args:
        return True
    cap = None  # claude keeps the last value
    for i, a in enumerate(args):
        if a.startswith("--max-cost-usd="):
            cap = a.split("=", 1)[1]
        elif a == "--max-cost-usd":
            cap = args[i + 1] if i + 1 < len(args) else None
    try:
        return cap is not None and float(cap) == 0
    except ValueError:
        return False


def main():
    try:
        command = json.load(sys.stdin)["tool_input"]["command"]
    except (ValueError, KeyError, TypeError):
        return 0
    if not isinstance(command, str) or "claude" not in command:
        return 0
    if all(args is None or is_free(args) for args in map(eval_args, simple_commands(command))):
        return 0
    print("blocked: a paid `claude plugin eval` typed by hand skips the pilot, run-count and trace checks. Use:\n"
          f"  python3 {SCRIPT} preflight ARM CASE [flags]\n"
          f"  python3 {SCRIPT} run ARM OUT.json --runs N --expect-runs TOTAL --max-cost-usd X [flags]\n"
          "ARM is a plugin directory; --ablation with-without adds the no-plugin arm; the skill\n"
          "`test-rule-change` gives the steps. Free forms pass: --help, init, --max-cost-usd 0.",
          file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
