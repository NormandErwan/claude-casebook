"""The cases of an arm, and the text of their files.

A load at $0 lists no case, so the script finds them, as seen with loads on Claude Code 2.1.357."""
import os
import re

from .errors import die

SKIPPED_DIRS = {".git", "node_modules", "results", "mocks"}


def read_text(path):
    with open(path, encoding="utf-8-sig", errors="surrogateescape") as f:
        return f.read()


def split_prompt(text):
    """(frontmatter with its marks, request) of a prompt.md."""
    m = re.match(r"---[ \t]*\n.*?^---[ \t]*$\n?", text, re.S | re.M)
    return (m.group(0), text[m.end():]) if m else ("", text)


def frontmatter(text):
    """The lines between its marks; "" if none."""
    return "".join(split_prompt(text)[0].splitlines(True)[1:-1])


def yaml_name(text, path):
    """Top-level one-line `name:` value, None if absent; refuses any other form."""
    m = re.search(r"""^(["']?)name\1[ \t]*:[ \t]*(.*)\n?(.*)""", text, re.M)
    if not m:
        return None
    v = re.fullmatch(r"""(?:"([^"\\]+)"|'([^']+)'|([^\s"'|>&*!{\[#%@`].*?))(?:\s+#.*)?\s*""", m.group(2))
    if not v or re.match(r"[ \t]+[^\s#]", m.group(3)):
        die("run", f"cannot read the case name in {path}: write it on one line, `name: my-case`")
    return v.group(1) or v.group(2) or v.group(3)


def case_name(d):
    """prompt.md frontmatter, else case.yaml, else the dir name of a lone prompt.md."""
    texts = {}
    for n in ("prompt.md", "case.yaml"):
        if os.path.isfile(os.path.join(d, n)):
            with open(os.path.join(d, n), encoding="utf-8-sig") as f:
                texts[n] = f.read()
    name = yaml_name(frontmatter(texts.get("prompt.md", "")), os.path.join(d, "prompt.md"))
    if name is None and "case.yaml" in texts:
        path = os.path.join(d, "case.yaml")
        name = yaml_name(texts["case.yaml"], path)
        if name is None:
            die("run", f"no case name in {path}")
    return name or os.path.basename(d)


def find_cases(arm):
    """[(name, dir)] of the cases plugin eval loads: every evals/ dir at any depth, a
    skill's included. A case dir's own subdirs are not searched."""
    found, seen = [], set()

    def walk(d, in_evals):
        key = (os.path.realpath(d), in_evals)
        if key in seen:
            return
        seen.add(key)
        entries = sorted(os.listdir(d))
        if in_evals and any(os.path.isfile(os.path.join(d, n)) for n in ("case.yaml", "prompt.md")):
            found.append((case_name(d), d))
            return
        for n in entries:
            if n not in SKIPPED_DIRS and os.path.isdir(os.path.join(d, n)):
                walk(os.path.join(d, n), in_evals or n == "evals")

    walk(arm, False)
    return found


def case_names(arm):
    return [name for name, _ in find_cases(arm)]


def case_matches(pattern, name):
    """--case: whole name, case-sensitive; only * and ? are wildcards; "" is all."""
    regex = re.escape(pattern).replace(r"\*", ".*").replace(r"\?", ".")
    return not pattern or bool(re.fullmatch(regex, name, re.S))
