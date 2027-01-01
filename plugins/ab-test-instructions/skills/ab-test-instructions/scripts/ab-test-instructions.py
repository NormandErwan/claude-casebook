#!/usr/bin/env python3
"""A/B test a CLAUDE.md rule or a skill with `claude plugin eval`. Stdlib only.

plugin eval never loads a CLAUDE.md, so an arm is a plugin dir that holds its
text (claude-md.txt), and each launch puts this text before the request of
every case, as Claude Code does with a real file; skills come in as plugin
skills (roster name `<arm>:<skill>`). Each subcommand refuses a known way to
waste a paid run.

usage:
  ab-test-instructions.py edit FILE OLD NEW
      replace OLD by NEW only if OLD occurs exactly once ("@path" reads a file)
  ab-test-instructions.py build --out DIR [--claude-md FILE] [--skills DIR]... [--evals DIR]
      new arm dir; name = basename of DIR; later --skills wins
  ab-test-instructions.py diff ARM_A ARM_B PATH...
      arms must differ, and only under the named arm-relative paths
      (ignores .claude-plugin/plugin.json and evals/results/)
  ab-test-instructions.py preflight ARM CASE [--traces DIR] [plugin eval flags...]
      delivery checks, among them what the agent would receive of the CLAUDE.md, then a
      1-run pilot of CASE; not --runs/--case/--max-cost-usd;
      prints the end of the pilot's reply; a success writes the receipt `run` needs
  ab-test-instructions.py run ARM OUT.json --runs N --expect-runs TOTAL --max-cost-usd X
                          [--deciding CASE/CHECK]... [--second-judge M] [--traces DIR]
                          [plugin eval flags...]
      scored run with fixed flags; also writes OUT.runs.jsonl, has a second judge (default:
      claude-sonnet-5-6 after Haiku, no one after another judge; none: no one) read again each
      FAIL of the judge, and each PASS too on the checks named by --deciding, and lists both
      verdicts, split votes first; a PASS that both give with every vote is only counted.
      Sonnet costs about $0.008 per verdict, more for a long reply, paid from what the runs left of X. It is not launched when its estimated
      price is above that: an estimate, so X can be passed by a little. TOTAL: the agent
      runs announced, cases x runs x arms. Checks first what the agent would
      receive of the CLAUDE.md. Refuses --ablation with-without on an arm with a CLAUDE.md
      (both sides would receive it), another count, a repeated
      --case, and an arm not piloted as it is now with the same model and tools
  ab-test-instructions.py regrade OUT.json --max-cost-usd X [--deciding CASE/CHECK]... [--second-judge M]
      have the second judge read the verdicts that `run` left: too little budget, no
      verdict, or a deciding check not named then. Paid. Exit 1 when one is still without
      a second verdict
  ab-test-instructions.py compare OUT.md A.json B.json [C.json...] [--deciding CASE/CHECK]...
      passes/runs per case, grader and arm, then per-arm totals, split votes of the
      first judge, model and Claude Code version. Files of the same name, in different
      folders, are the stages of one arm: their runs are added up. --deciding, with two arms:
      the p-value of this check (Fisher's exact test, two-sided), printed too, and at 5 or 15
      runs per arm what to conclude, at p < 0.01 then p < 0.05, both divided by the number of
      deciding checks. The second judge's verdict replaces the
      first one's; warns when one is missing, or when the arms had other --deciding checks.
      Refuses arms whose numbers of runs, graders (names or
      texts) or --ablation mode differ; warns when a result does not store the
      texts, and when the arms ran, or may have run, on different models. The
      model comes from OUT.runs.jsonl, else the one asked for, "(requested)"
  ab-test-instructions.py grade GRADER.md OUT.json [--pass DIR] [--fail DIR] [--replies DIR]
                            [--judge-model M] [--runs N] [--max-cost-usd X]
      have the judge grade stored replies with one check, to try a new text of it, or
      another judge (default: haiku), without paying for the agent again. DIR holds one
      .md or .txt file per reply: those known to deserve a PASS, a FAIL, or neither
      known. Prints each verdict with its votes, then the wrong ones; exit 1 when a
      reply got no verdict or a run failed. The judge sees the reply and the check, not the
      request: the text of the check must stand without it. --runs: readings of each reply;
      --max-cost-usd stops between two readings, not inside one. Paid: the judge's price,
      about $0.0005 per reply and reading on Haiku 5.5, $0.002 on Haiku 4.5, $0.008 on
      Sonnet 5.6, plus one short Haiku reply per reading. To compare judges, give full
      model ids: the model behind a short name can change
  ab-test-instructions.py scan DIR
      look for secrets in kept traces, before committing them: every file of DIR,
      and the text inside its JSON. Prints where, never the value; exit 1 on a
      possible secret, or when Betterleaks is missing or fails. preflight and run
      scan what they keep, and only warn. Needs: pip install betterleaks-cli

preflight and run keep each run's trace.jsonl and workspace (files/) in
DIR/<arm>/<UTC time>-<pilot|run>/<case>/<with|without>-<run>/, the pilot's result
in pilot.json beside its cases. A run stopped before its result, or missing from it,
has its trace under no-result/ or not-in-result/ instead. DIR: --traces, else $AB_TEST_INSTRUCTIONS_TRACES, else
~/.cache/claude-eval-traces; not inside the repository under test. Receipts are in
DIR/<arm>/receipts/.
"""
import bisect
import contextlib
import filecmp
import glob
import hashlib
import http.server
import json
import math
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time

CLAUDE_MD = "claude-md.txt"  # in the arm; not CLAUDE.md, which plugin validation warns about
BASH_WRITE = re.compile(r"(^|[^>])>{1,2}\s*[^&\s]|\bsed\s+-i\b|\btee\b|\bmv\b|\bcp\b")
IGNORED = (".claude-plugin/plugin.json", "evals/results")


def die(cmd, msg):
    sys.exit(f"ab-test-instructions {cmd}: {msg}")


def usage():
    print(__doc__.strip(), file=sys.stderr)
    sys.exit(2)


def has_flag(flags, name):
    """True for `--x val` and `--x=val`."""
    return any(f.split("=")[0] == name for f in flags)


def arm_name(arm):
    """The arm's name, its directory's; `.` resolves too."""
    return os.path.basename(os.path.abspath(arm))


def cache_dir(name):
    cache = os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache")
    return os.path.join(cache, name)


def take_flag(flags, name):
    """(value, flags without it) of a one-value flag, the last one given; None if absent."""
    value, rest, flags = None, [], list(flags)
    while flags:
        f = flags.pop(0)
        if f.split("=")[0] != name:
            rest.append(f)
            continue
        value = f.partition("=")[2] if "=" in f else flags.pop(0) if flags else ""
        if not value or value.startswith("-"):
            sys.exit(f"ab-test-instructions: {name} needs a value")
    return value, rest


def take_deciding(cmd, flags):
    """({"CASE/CHECK"}, flags without `--deciding CASE/CHECK`), a flag that repeats or takes
    several values."""
    found, rest, taking = [], [], False
    for f in flags:
        if f.startswith("-"):
            taking = f.split("=")[0] == "--deciding"
            if taking:
                found.append([f.partition("=")[2]] if "=" in f else [])
                continue
        (found[-1] if taking else rest).append(f)
    for values in found:
        if not values or not all(re.fullmatch(r"[^/].*/.*[^/]", v) for v in values):
            die(cmd, f"--deciding {' '.join(values)}: write CASE/CHECK, like `my-case/my-check`")
    return {v for values in found for v in values}, rest


# edit: arm text derived by one checked edit, never by regex.

def edit(args):
    if len(args) != 3:
        usage()

    def arg(s):
        if s.startswith("@"):
            with open(s[1:], encoding="utf-8") as f:
                return f.read()
        return s

    path, old, new = args[0], arg(args[1]), arg(args[2])
    with open(path, encoding="utf-8") as f:
        text = f.read()
    n = text.count(old)
    if n != 1:
        die("edit", f"{path}: expected 1 match, found {n}: {old[:60]!r}")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text.replace(old, new))
    print(f"ab-test-instructions edit: {path}: 1 edit")


# build

def build(args):
    opts = {"--out": None, "--claude-md": None, "--evals": None}
    skills = []
    while args:
        if len(args) < 2 or (args[0] not in opts and args[0] != "--skills"):
            die("build", f"unknown or incomplete arg: {args[0]}")
        if args[0] == "--skills":
            skills.append(args[1])
        else:
            opts[args[0]] = args[1]
        args = args[2:]
    out, claude_md, evals = opts["--out"], opts["--claude-md"], opts["--evals"]
    if not out:
        die("build", "--out required")
    if os.path.lexists(out):
        die("build", f"{out} exists: build each arm fresh")
    name = os.path.basename(os.path.normpath(out))
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name):
        die("build", f"arm name '{name}': lowercase letters, digits, dashes")
    if claude_md and not os.path.isfile(claude_md):
        die("build", f"no file {claude_md}")
    for d in skills + ([evals] if evals else []):
        if not os.path.isdir(d):
            die("build", f"no dir {d}")

    os.makedirs(os.path.join(out, ".claude-plugin"))
    with open(os.path.join(out, ".claude-plugin", "plugin.json"), "w") as f:
        f.write(f'{{\n  "name": "{name}",\n  "version": "0.0.0",\n  "description": "A/B arm {name}"\n}}\n')

    for d in skills:
        for s in sorted(glob.glob(os.path.join(d, "*", "SKILL.md"))):
            src = os.path.dirname(s)
            dst = os.path.join(out, "skills", os.path.basename(src))
            shutil.rmtree(dst, ignore_errors=True)  # later --skills wins
            # plugin eval would load a skill's own evals/ as cases of the arm.
            shutil.copytree(src, dst, symlinks=True, ignore=lambda d, names, top=src:
                            {"__pycache__", *(["evals"] if d == top else [])} & set(names))

    if claude_md:
        shutil.copyfile(claude_md, os.path.join(out, CLAUDE_MD))

    if evals:
        shutil.copytree(evals, os.path.join(out, "evals"), symlinks=True)

    n = len(glob.glob(os.path.join(out, "skills", "*", "SKILL.md")))
    print(f"arm {name}: {n} skills, claude-md: {claude_md or 'none'}, evals: {evals or 'none'}")


# CLAUDE.md: put before the request of each case, in a copy of the arm made for one launch.

def split_prompt(text):
    """(frontmatter with its marks, request) of a prompt.md."""
    m = re.match(r"---[ \t]*\n.*?^---[ \t]*$\n?", text, re.S | re.M)
    return (m.group(0), text[m.end():]) if m else ("", text)


def read_text(path):
    with open(path, encoding="utf-8-sig", errors="surrogateescape") as f:
        return f.read()


def has_claude_md(arm):
    return os.path.isfile(os.path.join(arm, CLAUDE_MD))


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


# diff

def tree_diff(a, b, rel=""):
    """Top-most differing paths: only on one side, file vs dir, or content."""
    names = set(os.listdir(a) if os.path.isdir(a) else []) | set(os.listdir(b) if os.path.isdir(b) else [])
    for n in sorted(names):
        p, pa, pb = f"{rel}{n}", os.path.join(a, n), os.path.join(b, n)
        if not (os.path.exists(pa) and os.path.exists(pb)):
            yield p
        elif os.path.isdir(pa) and os.path.isdir(pb):
            yield from tree_diff(pa, pb, p + "/")
        elif os.path.isdir(pa) or os.path.isdir(pb) or not filecmp.cmp(pa, pb, shallow=False):
            yield p


def under(p, prefix):
    return p == prefix or p.startswith(prefix + "/")


def diff(args):
    if len(args) < 3:
        usage()
    a, b, allowed = args[0].rstrip("/"), args[1].rstrip("/"), [p.rstrip("/") for p in args[2:]]
    for arm in (a, b):
        if not os.path.isdir(arm):
            die("diff", f"no dir {arm}")
    diffs = [p for p in tree_diff(a, b) if not any(under(p, i) for i in IGNORED)]
    if not diffs:
        die("diff", f"{a} and {b} are identical: the arms test nothing")
    bad = False
    for p in diffs:
        if any(under(p, x) for x in allowed):
            print(f"  expected: {p}")
        else:
            print(f"  UNEXPECTED: {p}", file=sys.stderr)
            bad = True
    if bad:
        die("diff", f"arms differ outside {' '.join(allowed)}")
    print(f"ab-test-instructions diff: differ only in: {' '.join(allowed)}")


# traces: what a run leaves for reading it afterwards.

CREDENTIALS = re.compile(r"(^|[._-])(credentials?|secrets?)([._-]|$)|^\.env(\.|$)|^\.?netrc$"
                         r"|^id_(rsa|dsa|ecdsa|ed25519)|\.(pem|key|p12|env)$|^\.claude\.json|^\.envrc$"
                         r"|^\.(npmrc|pypirc)$|(^|[._-])tokens?(\.(txt|json))?$|^\.pgpass$|^service-account|^hosts\.yml$", re.I)


def take_traces(flags):
    """(traces root, flags without --traces): --traces, else $AB_TEST_INSTRUCTIONS_TRACES,
    else the user cache."""
    given, rest = take_flag(flags, "--traces")
    root = given or os.environ.get("AB_TEST_INSTRUCTIONS_TRACES") or cache_dir("claude-eval-traces")
    return os.path.abspath(os.path.expanduser(root)), rest


def git_dir(path):
    """Git dir of the repository holding `path`, shared by its worktrees; None outside one."""
    d = os.path.realpath(path)
    while True:
        g = os.path.join(d, ".git")
        if os.path.isdir(g):
            return os.path.realpath(g)
        if os.path.isfile(g):  # worktree or submodule: "gitdir: <path>"
            with open(g) as f:
                g = os.path.join(d, f.read().partition(":")[2].strip())
            common = os.path.join(g, "commondir")
            if os.path.isfile(common):
                with open(common) as f:
                    g = os.path.join(g, f.read().strip())
            return os.path.realpath(g)
        if d == os.path.dirname(d):
            return None
        d = os.path.dirname(d)


def check_traces(cmd, root, arm):
    tested = {git_dir(arm), git_dir(os.getcwd())} - {None}
    if git_dir(root) in tested or under(os.path.realpath(root), os.path.realpath(arm)):
        die(cmd, f"traces dir {root} is inside the repository of the arm or of the current directory: pass --traces DIR outside it")


def new_dir(path):
    """Create `path`, or `path`-2, -3... when taken: never an existing dir."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    n, d = 1, path
    while True:
        try:
            os.mkdir(d, 0o700)
            return d
        except FileExistsError:
            n += 1
            d = f"{path}-{n}"


def new_batch(cmd, root, arm, kind):
    """<root>/<arm>/<UTC time>-<kind>, created before the paid run needs it."""
    name = arm_name(arm)
    try:
        return new_dir(os.path.join(root, name, time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + "-" + kind))
    except OSError as e:
        die(cmd, f"cannot write traces: {e}")


def read_events(trace):
    """Events of a trace; skips a line cut short by a killed run."""
    events = []
    with open(trace, errors="replace") as f:
        for line in f:
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if isinstance(e, dict):
                events.append(e)
    return events


def blocks(event):
    """Content blocks of a message event; [] for any other shape."""
    msg = event.get("message")
    content = msg.get("content") if isinstance(msg, dict) else None
    return [c for c in content if isinstance(c, dict)] if isinstance(content, list) else []


def run_root(trace):
    """<root>/out/trace.jsonl -> <root>, the run's kept temp dir."""
    return os.path.dirname(os.path.dirname(trace))


def workspace(trace):
    """The run's cwd per its init event, None unless a dir of its own in the run root."""
    cwd = next((e.get("cwd") for e in read_events(trace) if e.get("subtype") == "init"), None)
    root, ws = os.path.realpath(run_root(trace)), os.path.realpath(cwd or "/")
    # A dir that also holds the trace is more than the workspace.
    if ws == root or not under(ws, root) or under(os.path.realpath(trace), ws) or not os.path.isdir(ws):
        return None
    return ws


def keep_run(trace, batch, case, arm, i):
    """Copy a run's trace and workspace under `batch`, nothing else: its temp dir
    also holds the session's config. Returns the kept trace, or None on a failure:
    the temp dir then holds the only copy."""
    omitted = []

    def skip(d, names):
        out = [n for n in names if CREDENTIALS.search(n) or not (
            os.path.islink(os.path.join(d, n)) or os.path.isfile(os.path.join(d, n))
            or os.path.isdir(os.path.join(d, n)))]
        omitted.extend(os.path.relpath(os.path.join(d, n), ws) for n in out)
        return out

    label = f"{case} {arm}-{i}"
    try:
        unlock(run_root(trace))
        slug = re.sub(r"[^\w.-]+", "-", case).lstrip(".") or "case"
        dest = new_dir(os.path.join(batch, slug, f"{arm}-{i}"))
        kept, files = os.path.join(dest, "trace.jsonl"), os.path.join(dest, "files")
        shutil.copyfile(trace, kept)
        ws = workspace(trace)
        if ws:
            shutil.copytree(ws, files, symlinks=True, ignore=skip)
            # Git never commits a path named .git, and commits the dir holding
            # one as a bare link: renamed, so a traces repository keeps the files.
            for d, dirs, names in os.walk(files):
                if ".git" in dirs + names:
                    os.rename(os.path.join(d, ".git"), os.path.join(d, "dot-git"))
                    dirs[:] = [n for n in dirs if n != ".git"]
        else:
            print(f"ab-test-instructions: {label}: no workspace found in the trace, kept the trace only",
                  file=sys.stderr)
    except Exception as e:  # any failure: the paid run's only copy must stay
        print(f"ab-test-instructions: {label}: traces not kept ({str(e)[:300]}); left in {run_root(trace)}",
              file=sys.stderr)
        return None
    if omitted:
        print(f"ab-test-instructions: {label}: {len(omitted)} workspace entries not kept "
              f"(name of a secret, or special file): {', '.join(omitted[:10])}", file=sys.stderr)
    return kept


# scan: secrets in what is kept. Betterleaks detects them; this part hands it the
# text inside JSON, where escaped quotes hide a password from it, and says where.

NO_SCANNER = "Betterleaks is not installed: pip install betterleaks-cli"
SCAN_RULES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "betterleaks.toml")


def json_text(value, key=""):
    """Every key and value of a JSON value, one string each, a value after its key.
    A string that holds JSON itself (a tool's output) is also read as JSON."""
    if isinstance(value, dict):
        for k, v in value.items():
            if isinstance(v, dict):
                yield k
            yield from json_text(v, f"{k}: ")
    elif isinstance(value, list):
        if key:
            yield key
        for v in value:
            yield from json_text(v, key)
    else:
        yield f"{key}{value}"
        if isinstance(value, str) and value.lstrip()[:1] in ("{", "["):
            try:
                yield from json_text(json.loads(value))
            except ValueError:
                pass


def write_json_text(src, dest):
    """Write the text inside a .json or .jsonl file. Returns where each source line
    starts in it: [(line of dest, line of src)]; src line None for a whole .json."""
    with open(src, encoding="utf-8-sig", errors="replace") as f:
        whole = f.read()
    parts = list(enumerate(whole.split("\n"), 1))
    if not src.endswith(".jsonl"):
        try:
            json.loads(whole)
            parts = [(None, whole)]
        except (ValueError, RecursionError):
            pass  # several documents, one per line
    at, starts = 1, []
    with open(dest, "w", encoding="utf-8", errors="replace") as f:
        for line, part in parts:
            try:
                text = "\n".join(json_text(json.loads(part)))
            except (ValueError, RecursionError):
                continue  # Betterleaks also reads the file itself
            starts.append((at, line))
            f.write(text + "\n")
            at += text.count("\n") + 1
    return starts


def unpack(pack, dest):
    """Write the objects of a git pack as loose ones, which Betterleaks reads. In a new
    repository: git would run what the configuration of the kept one asks for."""
    try:
        subprocess.run(["git", "init", "-q", "--bare", "--template=", dest], check=True, capture_output=True)
        with open(pack, "rb") as f:
            subprocess.run(["git", "-C", dest, "unpack-objects", "-q"], stdin=f, check=True, capture_output=True)
    except (OSError, subprocess.CalledProcessError):
        raise ValueError(f"git could not unpack {pack}") from None


def readable_files(paths):
    """The regular files under `paths`, but for a .git: that of the traces repository
    keeps what was removed, and a run's is kept as dot-git. Raises when one cannot be read: Betterleaks
    would skip it and still call the scan complete."""
    def stop(e):
        raise e

    for path in paths:
        tree = [(os.path.dirname(path), [], [os.path.basename(path)])] if os.path.isfile(path) \
            else os.walk(path, onerror=stop)
        for d, dirs, names in tree:
            dirs[:] = [n for n in dirs if n != ".git"]
            for p in (os.path.join(d, n) for n in names):
                if os.path.islink(p) or not os.path.isfile(p):
                    continue
                if not os.access(p, os.R_OK):
                    raise ValueError(f"cannot read {p}")
                yield p


def run_betterleaks(paths, report):
    """The findings of a complete scan, [(value's fingerprint, what, path, line)]."""
    # The user's own settings could send each secret to its provider, or skip rules.
    env = {k: v for k, v in os.environ.items() if not k.startswith("BETTERLEAKS")}
    try:
        r = subprocess.run(
            ["betterleaks", "fs", *paths, "-c", SCAN_RULES, "--redact", "--validate=false",
             "--analyze=false", "--no-allow-signatures", "--no-color", "-s", "-o", report],
            env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace", timeout=600)
    except subprocess.TimeoutExpired:
        raise ValueError("Betterleaks did not finish in 10 minutes") from None
    # Not the exit code: 1 is both "found" and "no such file".
    try:
        with open(report) as f:
            res = json.load(f)
        complete = res["scan"]["state"] == "complete"
        hits = [(x["match"].get("fingerprint"), x.get("description") or x["rule_id"],
                 x["location"]["path"], x["location"].get("start_line")) for x in res["findings"]]
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        complete = False
    if not complete:
        # Its own message is left out: it could quote a value.
        raise ValueError(f"Betterleaks did not finish (exit {r.returncode}); it must be version 2, "
                         "see `betterleaks --version`")
    return hits


def group_by_value(as_text, raw):
    """[(what, [place])], one entry per distinct value, of hits in the text inside JSON
    and in the files themselves."""
    # Read raw, a value may take in the escape that follows it, and look like another one.
    told = {(path, line) for _, _, path, line in as_text}
    found = {}
    for value, what, path, line in as_text + [h for h in raw if h[2:] not in told]:
        places = found.setdefault(value or (path, line), (what, {}))[1]
        places.setdefault(path, set()).update({line} - {None})
    return [(what, [f"{p}:{n}" if n else p for p, lines in sorted(places.items())
                    for n in sorted(lines) or [None]]) for what, places in found.values()]


def find_secrets(paths):
    """[(what, [place])], one entry per distinct value. Raises OSError or ValueError,
    with the reason, unless the whole scan ran."""
    if not shutil.which("betterleaks"):
        raise ValueError(NO_SCANNER)
    paths = [os.path.realpath(p) for p in paths]  # it does not follow links
    with tempfile.TemporaryDirectory(prefix="ab-test-instructions-scan-") as tmp:
        sources, packs, texts = {}, {}, os.path.join(tmp, "texts")
        os.mkdir(texts)
        for i, src in enumerate(readable_files(paths)):
            dest = os.path.join(texts, f"{i}.txt")
            if src.endswith((".json", ".jsonl")):
                sources[dest] = (src, write_json_text(src, dest))
            elif src.endswith(".pack"):
                unpack(src, os.path.join(texts, f"{i}.git"))
                packs[f"{i}.git"] = src
        hits = run_betterleaks([*paths, texts], os.path.join(tmp, "report.json"))
    # Back from the files written above to those they came from.
    as_text, raw = [], []
    for value, what, path, line in hits:
        if path in sources:
            path, starts = sources[path]
            line = starts[bisect.bisect_right([at for at, _ in starts], line) - 1][1]
            as_text.append((value, what, path, line))
        elif under(path, texts):
            raw.append((value, what, packs[os.path.relpath(path, texts).split(os.sep)[0]], None))
        elif not any("/.git/" in path[len(p):] for p in paths if under(path, p)):
            raw.append((value, what, path, line))
    return group_by_value(as_text, raw)


def report_secrets(cmd, paths):
    """Print the possible secrets of `paths`: their number, None when not checked."""
    try:
        found = find_secrets([p for p in paths if os.path.exists(p)])
    except Exception as e:  # whatever fails, the paid run's result must stay usable
        print(f"ab-test-instructions {cmd}: WARNING NOT checked for secrets: {str(e) or repr(e)}. Do not commit "
              "the traces before `ab-test-instructions.py scan DIR` passes", file=sys.stderr)
        return None
    if found:
        print(f"ab-test-instructions {cmd}: WARNING {len(found)} possible secret{'s' * (len(found) > 1)} "
              "(values not shown):", file=sys.stderr)
        for what, places in found:
            more = f" and {len(places) - 3} more" if len(places) > 3 else ""
            print(f"  {what}: {', '.join(places[:3])}{more}", file=sys.stderr)
        print("  A real one: replace it where it was issued first, then remove it here before "
              "committing. Once pushed, deleting the file leaves it in the git history", file=sys.stderr)
    return len(found)


def scan(args):
    if len(args) != 1 or args[0].startswith("-"):
        usage()
    if not os.path.exists(args[0]):
        die("scan", f"no such file or directory: {args[0]}")
    n = report_secrets("scan", [os.path.abspath(args[0])])
    if n != 0:
        sys.exit(1)
    print(f"ab-test-instructions scan: no secret found in {args[0]}")


def warn_no_scanner(cmd):
    if not shutil.which("betterleaks"):
        print(f"ab-test-instructions {cmd}: WARNING the traces will not be checked for secrets. {NO_SCANNER}",
              file=sys.stderr)


def last_reply(events, n=15):
    """Last n lines of the final reply: the result event's, else the last assistant text."""
    texts = [e["result"] for e in events if e.get("type") == "result" and isinstance(e.get("result"), str)]
    if not texts:
        texts = [c["text"] for e in events if e.get("type") == "assistant"
                 for c in blocks(e) if c.get("type") == "text" and isinstance(c.get("text"), str)]
    reply = "\n".join(texts[-1].strip().splitlines()[-n:]) if texts else "(no reply in the trace)"
    return reply.encode("utf-8", "replace").decode()  # half an emoji cannot be printed


# summarize: per-run audit line from a kept trace.

def bare_id(model):
    """A model id without its release date or context size ("[1m]"): the same model
    is written with and without them."""
    return re.sub(r"(-\d{8})?(\[\w+\])?$", "", model)


def main_models(events):
    """The models that wrote the main agent's replies, normally one. Subagents may run
    on another model, and Claude Code signs its own messages <synthetic>."""
    said = [e["message"].get("model") for e in events if e.get("type") == "assistant"
            and not e.get("parent_tool_use_id") and isinstance(e.get("message"), dict)]
    return sorted({bare_id(m) for m in said if isinstance(m, str) and m != "<synthetic>"})


def summarize(trace):
    """Tool use of one run. `ungranted`: calls to a tool plugin eval removed
    (no --allow-tools grant): they fail as "No such tool available", not as
    permission denials."""
    s = {"skills": [], "tools": [], "files": [], "bash_writes": [], "denials": [],
         "ungranted": []}
    names, events = {}, read_events(trace)
    s["models"] = main_models(events)
    for e in events:
        if e.get("type") == "result":
            s["denials"] = [d.get("tool_name") for d in e.get("permission_denials") or []
                            if isinstance(d, dict)]
        if e.get("type") == "user":
            for c in blocks(e):
                if c.get("type") == "tool_result" and "No such tool available" in str(c.get("content")):
                    s["ungranted"].append(names.get(c.get("tool_use_id"), "?"))
        if e.get("type") != "assistant":
            continue
        for c in blocks(e):
            if c.get("type") != "tool_use":
                continue
            name, inp = c.get("name"), c.get("input")
            inp = inp if isinstance(inp, dict) else {}
            names[c.get("id")] = name
            s["tools"].append(name)
            if name == "Skill":
                s["skills"].append(inp.get("skill"))
            elif name in ("Write", "Edit", "NotebookEdit") and inp.get("file_path"):
                s["files"].append(inp["file_path"])
            elif name == "Bash" and BASH_WRITE.search(str(inp.get("command", ""))):
                s["bash_writes"].append(str(inp["command"])[:200])
    return s


def unlock(d):
    """Make a kept eval dir readable and writable: only <tempdir>/claude-eval-*,
    never elsewhere (False)."""
    d = os.path.realpath(d)
    if (os.path.dirname(d) != os.path.realpath(tempfile.gettempdir())
            or not os.path.basename(d).startswith("claude-eval-")):
        return False

    def writable(path):  # chmod u+rwX, so a read-only tree still goes
        if not os.path.islink(path):
            os.chmod(path, os.stat(path).st_mode | (0o700 if os.path.isdir(path) else 0o600))

    writable(d)
    for root, dirs, files in os.walk(d):
        for n in dirs + files:
            writable(os.path.join(root, n))
    return True


def remove_kept(d):
    """Delete a kept eval dir; False when `unlock` refuses it."""
    if not unlock(d):
        return False
    shutil.rmtree(os.path.realpath(d), ignore_errors=True)
    return True


# macOS: /tmp and /var/tmp resolve under /private.
SANDBOX_DENIED_TMP = ("/tmp", "/var/tmp", "/dev/shm", "/private/tmp", "/private/var/tmp")


def move_tmpdir():
    """plugin eval roots each run in $TMPDIR/claude-eval-*, and its sandbox
    denies writes to /tmp, /var/tmp and /dev/shm. Under them the deny wins over
    the run's own allowWrite: every Bash write fails "Read-only file system",
    the cwd-tracking file included, so each Bash call exits 1
    (anthropics/claude-code#104631). Root runs outside them instead:
    $AB_TEST_INSTRUCTIONS_TMPDIR (taken as given), else ~/.cache/claude-eval-tmp.
    Read-denied $HOME is fine: the run's allowRead re-opens its own root."""
    cur = os.path.realpath(tempfile.gettempdir())
    if not any(under(cur, d) for d in SANDBOX_DENIED_TMP):
        return
    new = os.path.realpath(os.environ.get("AB_TEST_INSTRUCTIONS_TMPDIR") or cache_dir("claude-eval-tmp"))
    os.makedirs(new, mode=0o700, exist_ok=True)
    os.environ["TMPDIR"] = new  # inherited by `claude plugin eval`
    tempfile.tempdir = None  # gettempdir() re-reads TMPDIR; remove_kept follows
    print(f"ab-test-instructions: TMPDIR {cur} -> {new} (plugin eval sandbox denies writes under /tmp)",
          file=sys.stderr)


def summary_path(src):
    return re.sub(r"\.json$", "", src) + ".runs.jsonl"


def judge_votes(grader):
    """The votes of a check read by the judge, True for a PASS; [] for a script check.
    A trimmed result keeps them only as text, "judge votes: PASS FAIL PASS"."""
    text = re.match(r"judge votes: (.*)", grader.get("explanation") or "")
    return grader.get("judgeVotes") or [v == "PASS" for v in (text[1].split() if text else [])]


def to_read(row):
    """What the second judge must read in a row of the summary: each FAIL of the judge,
    and each PASS on a deciding check."""
    return row["judge_fails"] + row.get("judge_passes", [])


def print_verdicts_read(cmd, rows):
    """The verdicts `to_read` with those of the second judge, split votes first."""
    errors = sum(bool(row["error"]) for row in rows)
    errors = f" ({errors} run{'s' if errors > 1 else ''} with an error, see `compare`)" if errors else ""
    words = lambda votes: " ".join("PASS" if v else "FAIL" for v in votes)

    def show(found, first, title):
        seconds = [v["second"] for _, v in found if v.get("second")]
        said = ([f"{sum(x['passed'] != first for x in seconds)} overturned by {seconds[0]['judge']}"] if seconds else []) + (
            [f"{len(found) - len(seconds)} not read again"] if len(seconds) < len(found) else [])
        print(f"ab-test-instructions {cmd}: {title}: {', '.join(said)}. Split votes first; `compare` counts the second verdict")
        for row, v in sorted(found, key=lambda x: len(set(x[1]["votes"])) == 1):
            second = v.get("second")
            # A PASS that both judges give without a doubt needs no look.
            if first and second and all(v["votes"] + second["votes"]):
                continue
            print(f"  {words(v['votes'])}{' -> ' + words(second['votes']) if second else ''}  "
                  f"{row['case']} {row['arm']}-{row['run']}, {v['check']}: {row['trace'] or 'no trace'}")

    fails = [(row, v) for row in rows for v in row["judge_fails"]]
    passes = [(row, v) for row in rows for v in row.get("judge_passes", [])]
    if fails:
        show(fails, False, f"{len(fails)} FAIL{'s' if fails[1:] else ''} from the judge{errors}")
    else:
        print(f"ab-test-instructions {cmd}: no FAIL from the judge{errors}")
    if passes:
        show(passes, True, f"{len(passes)} PASS{'es' if passes[1:] else ''} from the judge on the deciding checks")


def write_rows(out, rows):
    """Replace the summary of the result `out`."""
    path = summary_path(out)
    with open(path + ".new", "w", errors="backslashreplace") as f:
        f.writelines(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)
    os.replace(path + ".new", path)


def mark_deciding(out, deciding):
    """Note the `deciding` checks in the summary of the result `out`, with the PASSes of the
    judge on them, for the second judge to read. Returns those without a verdict there."""
    if not deciding:
        return []
    cases, rows, seen = {c["name"]: c for c in read_result(out)["cases"]}, read_summary(out), set()
    for row in rows:
        mine = {name[len(row["case"]) + 1:] for name in deciding if name.startswith(row["case"] + "/")}
        passes = row.setdefault("judge_passes", [])
        row["deciding"] = sorted(mine | set(row.get("deciding", [])))
        for g in cases[row["case"]]["arms"][row["arm"]][row["run"]].get("graders") or []:
            try:
                if g["name"] not in mine:
                    continue
                if g["passed"] and judge_votes(g) and g["name"] not in [v["check"] for v in passes]:
                    passes.append({"check": g["name"], "votes": judge_votes(g)})
                seen.add(f"{row['case']}/{g['name']}")
            except (LookupError, TypeError, AttributeError):
                pass  # an odd entry must not lose the others: a check without verdict is reported
    write_rows(out, rows)
    return sorted(deciding - seen)


def write_summaries(src, batch, judge="haiku"):
    """OUT.json -> OUT.runs.jsonl and the traces under `batch`, then delete the
    eval temp dirs copied there. True when each run has its trace."""
    out = summary_path(src)
    if os.path.exists(out):
        die("run", f"{out} exists")
    with open(src) as f:
        res = json.load(f)
    kept, rows, graders = set(), [], []
    for c in res["cases"]:
        for arm, runs in c["arms"].items():
            for i, r in enumerate(runs):
                row = {"case": c["name"], "arm": arm, "run": i, "score": r.get("score"),
                       "cost_usd": r.get("costUsd"), "error": r.get("error"), "trace": None,
                       "judge": judge, "judge_fails": []}
                rows.append(row)
                graders.append(r.get("graders") or [])
                t = r.get("tracePath")
                if t and os.path.exists(t):
                    copy = keep_run(t, batch, c["name"], arm, i)
                    row["trace"] = copy or t
                    if copy:
                        kept.add(run_root(t))
    # Every trace is safe before any is read: one odd event must not lose the rest.
    with open(out, "w", errors="backslashreplace") as f:
        for row, checks in zip(rows, graders):
            try:
                row["judge_fails"] = [{"check": g["name"], "votes": judge_votes(g)} for g in checks
                                      if not g["passed"] and judge_votes(g)]
                if row["trace"]:
                    row.update(summarize(row["trace"]))
            except Exception as e:
                row["summary_error"] = repr(e)[:300]
                print(f"ab-test-instructions run: {row['trace']} not summarised: {e!r}", file=sys.stderr)
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    removed = sum(remove_kept(d) for d in kept)
    print(f"ab-test-instructions run: {len(rows)} runs -> {out}; traces in {batch}; {removed} temp dirs removed")
    return all(row["trace"] for row in rows)


def eval_dirs():
    return set(glob.glob(os.path.join(glob.escape(tempfile.gettempdir()), "claude-eval-*")))


def keep_unscored(dirs, batch, why, label):
    """Traces that no readable result lists, under `batch`/`label`. The temp dirs
    stay: another launch may be writing in one of them."""
    copies = [keep_run(t, batch, label, os.path.basename(d), 0) for d in sorted(dirs)
              for t in [os.path.join(d, "out", "trace.jsonl")] if os.path.isfile(t)]
    print(f"ab-test-instructions: WARNING {why}. {sum(map(bool, copies))} of "
          f"{len(copies)} traces kept in {batch}; temp dirs left in {tempfile.gettempdir()}", file=sys.stderr)


def read_result(path):
    """Result JSON of a launch, None when missing or cut short."""
    try:
        with open(path) as f:
            res = json.load(f)
    except (FileNotFoundError, ValueError):
        return None
    return res if isinstance(res, dict) and isinstance(res.get("cases"), list) else None


# launch: the paid command.

GRACE_S = 10  # for claude to write its partial result once told to stop
STOPPED = []  # not empty once this script was told to stop: launch nothing more


def end_group(p):
    """Kill what is left of `p`, started in its own session."""
    try:
        os.killpg(p.pid, signal.SIGKILL)
    except ProcessLookupError:  # nothing left in the group
        pass
    p.wait()


def launch(cmd, argv, output=None, kept="keeping the traces"):
    """Exit code of the paid `argv`, 130 when interrupted; its output goes to the
    file `output` if given. A tool's time limit sends SIGTERM: claude gets it too,
    then GRACE_S to finish, and its process group ends with it. The caller then
    keeps the traces: later signals no longer interrupt this script."""
    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, lambda *_: STOPPED.append(True))
    p = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=output, stderr=output,
                         start_new_session=True)
    while not STOPPED:
        try:
            return p.wait(0.2)
        except subprocess.TimeoutExpired:
            pass
    print(f"ab-test-instructions {cmd}: interrupted, {kept}", file=sys.stderr)
    p.terminate()
    try:
        p.wait(GRACE_S)
    except subprocess.TimeoutExpired:
        pass
    end_group(p)
    return 130


# receipt: proof that this very arm had its pilot, under the same model and tools.

# Flags that change neither the arm nor how a run behaves.
LAUNCH_FLAGS = {"--case", "--runs", "--expect-runs", "--max-cost-usd", "--ablation", "--concurrency", "-j",
                "--output-dir", "--json", "--report", "--no-publish", "--publish-report", "--threshold",
                "--keep-temp", "--trust-plugin", "--verbose", "--traces"}


def split_tools(values):
    return [t.strip() for v in values for t in v.split(",")]


def pilot_state(arm, flags):
    """What a pilot vouches for: {part: value}, the arm's files and the run's setup."""
    files = {}
    for d, dirs, names in os.walk(arm):
        rel = os.path.relpath(d, arm)
        dirs[:] = [n for n in dirs if n not in ("__pycache__", ".git")
                   and os.path.normpath(os.path.join(rel, n)) != "evals/results"]
        for n in names + [n for n in dirs if os.path.islink(os.path.join(d, n))]:
            path = os.path.join(d, n)
            h = hashlib.sha256()
            if os.path.islink(path):
                h.update(b"link " + os.fsencode(os.readlink(path)) + b"\n")
            if os.path.isfile(path):
                with open(path, "rb") as f:
                    h.update(f.read())
            files[os.path.normpath(os.path.join(rel, n))] = h.hexdigest()
    opts = parse_flags(flags)
    tools = lambda name: sorted(set(split_tools(opts.pop(name, []))))
    return {"arm files": files, "model": (opts.pop("--model", None) or [None])[-1],
            "granted tools": tools("--allow-tools"), "disallowed tools": tools("--disallow-tools"),
            "scaffold": opts.pop("--scaffold", None) is not None and opts.pop("--no-scaffold", None) is None,
            "other flags": {k: v for k, v in sorted(opts.items())
                            if k not in LAUNCH_FLAGS and not re.fullmatch(r"-j\d+", k)}}


def receipts_dir(root, arm):
    return os.path.join(root, arm_name(arm), "receipts")


def state_key(state):
    return hashlib.sha256(json.dumps(state, sort_keys=True).encode()).hexdigest()


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def write_receipt(root, arm, state, pilot):
    """One receipt per arm state and case: the case's last pilot, failed or not."""
    d = receipts_dir(root, arm)
    os.makedirs(d, exist_ok=True)
    # Relative, so that a traces dir cloned elsewhere still resolves.
    if pilot["trace"] and under(pilot["trace"], root):
        pilot = {**pilot, "trace": os.path.relpath(pilot["trace"], root)}
    key = state_key({"state": state, "case": pilot["case"]})
    with open(os.path.join(d, key + ".json"), "w") as f:
        json.dump({**pilot, "state": state}, f, indent=1, sort_keys=True)


def differences(old, new):
    out = []
    for part in new:
        a, b = old.get(part), new[part]
        if a == b:
            continue
        if part == "arm files":
            names = sorted(n for n in {*(a or {}), *b} if (a or {}).get(n) != b.get(n))
            out.append(f"{part}: {', '.join(names[:5])}{f' and {len(names) - 5} more' if names[5:] else ''}")
        else:
            out.append(f"{part}: pilot {a!r}, this run {b!r}")
    return out


def claude_version():
    """The installed Claude Code's version, None when it does not say."""
    try:
        said = subprocess.run(["claude", "--version"], capture_output=True, text=True, errors="replace", timeout=30,
                              stdin=subprocess.DEVNULL).stdout
    except (OSError, subprocess.TimeoutExpired):
        return None
    found = re.search(r"\d+\.\d+\.\d+\S*", said)
    return found[0] if found else None


def read_receipts(roots, arm, state):
    """({case: its last pilot in this `state`}, [(number of differences, pilot, differences)]
    of the successful pilots in another state)."""
    last, others = {}, []
    for root in roots:
        for path in glob.glob(os.path.join(glob.escape(receipts_dir(root, arm)), "*.json")):
            try:
                with open(path) as f:
                    r = json.load(f)
                diffs = differences(r["state"], state)
                case, date, failed = r["case"], r["date"], r["failed"]
                label = f"{case}, {date}, ${r['cost_usd'] or 0:.4f}"
                trace = os.path.join(root, r["trace"] or "")
            except (OSError, ValueError, KeyError, TypeError, AttributeError):
                continue  # unreadable receipt: no proof
            if diffs:
                others += [] if failed else [(len(diffs), label, diffs)]
            elif case not in last or date > last[case]["date"]:
                last[case] = {"date": date, "failed": failed, "label": label, "trace": trace,
                              "claude_version": r.get("claude_version")}
    return last, others


def check_receipt(arm, flags, traces, picked):
    """Refuse an arm whose current state had no successful pilot, or a picked case
    whose last pilot failed; else print the pilots' traces. Looks in `traces` and
    in the default traces dir."""
    name = arm_name(arm)
    roots = list(dict.fromkeys([traces, take_traces([])[0]]))
    last, others = read_receipts(roots, arm, pilot_state(arm, flags))
    again = "run `preflight` on this arm with these case flags, and read its trace"
    for case in picked:
        if case in last and last[case]["failed"]:
            die("run", f"the last pilot of {case} failed: {last[case]['failed']}\n{again}")
    good = {case: pilot for case, pilot in last.items() if not pilot["failed"]}
    if not good and others:
        _, label, diffs = min(others)
        die("run", f"the pilot of {name} ({label}) differs from this run:\n  " + "\n  ".join(diffs) + f"\n{again}")
    if not good:
        die("run", f"no successful pilot of {name} in {' or '.join(roots)}: {again}")
    now_on = claude_version()
    for case in [c for c in good if c in picked] or good:
        pilot = good[case]
        print(f"ab-test-instructions run: pilot of {name} ({pilot['label']}): {pilot['trace']}", flush=True)
        if not os.path.exists(pilot["trace"]):
            print("ab-test-instructions run: WARNING that trace is gone from disk", file=sys.stderr)
        # Not part of the pilot's state: another version is a doubt, not a refusal.
        version = pilot["claude_version"]
        if version and now_on and version != now_on:
            print(f"ab-test-instructions run: WARNING the pilot of {case} ran on Claude Code {version}, this run on "
                  f"{now_on}: an update can change what a session loads. In doubt, run `preflight` again",
                  file=sys.stderr)
    print("ab-test-instructions run: launch only if you have read these traces: a rule other than the "
          "tested one firing there is a fixture fault to fix first", flush=True)
    bare = [c for c in picked if c not in good]
    if bare:
        print(f"ab-test-instructions run: WARNING no pilot of its own: {', '.join(bare)}", file=sys.stderr)


# dry runs: what the model would receive, seen by a stand-in for its API.

class StandIn(http.server.BaseHTTPRequestHandler):
    """Keeps each request, answers with an error."""

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if self.path.split("?")[0].endswith("/v1/messages"):
            self.server.bodies.append(body)
        said = b'{"type":"error","error":{"type":"invalid_request_error","message":"delivery check: no model here"}}'
        self.send_response(400)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(said)))
        self.end_headers()
        self.wfile.write(said)

    def log_message(self, *_):
        pass


def conversation(body):
    """[(role, text) of each block] of a request to the model; [] for any other body."""
    try:
        messages = json.loads(body)["messages"]
    except (ValueError, KeyError, TypeError):
        return []
    talk = []
    for m in messages:
        content = m.get("content")
        texts = [content] if isinstance(content, str) else [c.get("text") or "" for c in blocks({"message": m})]
        talk += [(m.get("role"), text) for text in texts]
    return talk


def dry_run(argv, cwd=None):
    """([`conversation` of each request that `argv` sends], its last lines).
    No model is called: it talks to a server of this script and has no credential."""
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), StandIn)
    server.bodies = []
    threading.Thread(target=server.serve_forever, args=(0.05,), daemon=True).start()
    p = None
    with tempfile.TemporaryDirectory(prefix="delivery-check-") as home, tempfile.TemporaryFile("w+", errors="replace") as output:
        env = {k: v for k, v in os.environ.items() if not k.startswith(("ANTHROPIC", "CLAUDE", "CCR_", "AI_AGENT"))}
        env.update(HOME=home, TMPDIR=home, CLAUDE_CONFIG_DIR=os.path.join(home, "config"), ANTHROPIC_API_KEY="delivery-check",
                   ANTHROPIC_BASE_URL=f"http://127.0.0.1:{server.server_port}",
                   CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", NO_PROXY="127.0.0.1", no_proxy="127.0.0.1")
        try:
            p = subprocess.Popen(argv, env=env, cwd=cwd, stdin=subprocess.DEVNULL, stdout=output, stderr=output,
                                 start_new_session=True)
            try:
                p.wait(180)
            except subprocess.TimeoutExpired:
                print("stopped after 180 s", file=output, flush=True)
        finally:
            if p:
                end_group(p)
            server.shutdown()
            server.server_close()
        output.seek(0)
        said = "\n  ".join(output.read().strip().splitlines()[-5:])
    return [talk for talk in map(conversation, server.bodies) if talk], said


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


def check_received(cmd, arm, sent, block, case, flags):
    """Refuse a launch where the agent would not get the CLAUDE.md like a real one: whole, in a
    block of its own, in the user's message, before the request. Claude Code does this with a text
    between <system-reminder> tags, but does not document it: checked before each launch."""
    d = next(d for name, d in find_cases(arm) if name == case)
    request = split_prompt(read_text(os.path.join(d, "prompt.md")))[1].strip()
    report = os.path.join(os.path.dirname(sent), "dry-report")
    os.mkdir(report)
    # The last value of a flag wins: these override the caller's.
    talks, said = dry_run(eval_cmd(sent, flags, [
        "--case", case, "--runs", "1", "--max-cost-usd", "1", "--output-dir", report,
        "--report", os.path.join(report, "report.html")]))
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
    print(f"ab-test-instructions {cmd}: ok   the agent receives the CLAUDE.md whole, before the request "
          f"({len(block)} characters; delivery check)", flush=True)


# preflight

def eval_cmd(arm, flags, extra):
    return ["claude", "plugin", "eval", arm, *flags, "--ablation", "none",
            "--trust-plugin", "--no-publish", *extra]


def fail(msg):
    sys.exit(f"ab-test-instructions preflight: FAIL {msg}")


def ok(msg):
    print(f"ab-test-instructions preflight: ok   {msg}")


def granted(flags):
    """Tool names given to --allow-tools."""
    return split_tools(parse_flags(flags).get("--allow-tools", []))


def check_sandbox(flags):
    if not any(t == "Bash" or t.startswith("Bash(") for t in granted(flags)):
        return ok("no Bash grant: sandbox not needed")
    missing = [b for b in ("bwrap", "socat") if not shutil.which(b)]
    if missing:
        fail(f"Bash granted but {', '.join(missing)} missing: plugin eval refuses Bash; "
             "install (Debian/Ubuntu): apt-get update && apt-get install -y bubblewrap socat")
    ok("Bash sandbox backends present")


def scaffold_script(yaml_text):
    """scaffold_script value: quotes stripped, trailing `# comment` dropped."""
    m = re.search(r"^\s*scaffold_script:[ \t]*(.*)$", yaml_text, re.M)
    if not m:
        return None
    v = m.group(1).strip()
    q = re.match(r"""(["'])(.*?)\1""", v)
    return q.group(2) if q else re.sub(r"\s+#.*$", "", v).strip() or None


def check_scaffolds(arm):
    n = 0
    for case_yaml in sorted(glob.glob(os.path.join(arm, "evals", "*", "case.yaml"))):
        case_dir = os.path.dirname(case_yaml)
        with open(case_yaml) as f:
            script = scaffold_script(f.read())
        if not script:
            continue
        scaffold = os.path.join(case_dir, script)
        if not os.path.isfile(scaffold):
            fail(f"{os.path.relpath(scaffold, arm)} named in case.yaml does not exist")
        with tempfile.TemporaryDirectory() as ws:
            for step in (scaffold, os.path.join(case_dir, "check.sh")):
                if not os.path.exists(step):
                    continue  # check.sh is optional
                # plugin eval gives a scaffold PATH only: a tool found through
                # another inherited var here would be missing in the run.
                r = subprocess.run(["bash", os.path.abspath(step)], cwd=ws,
                                   env={"PATH": os.environ.get("PATH", "")},
                                   capture_output=True, text=True, stdin=subprocess.DEVNULL)
                if r.returncode:
                    fail(f"{os.path.relpath(step, arm)} exit {r.returncode}: {r.stderr.strip()[-300:]}")
        n += 1
    ok(f"{n} scaffolds green")


def check_load(arm, flags):
    r = subprocess.run(eval_cmd(arm, flags, ["--max-cost-usd", "0"]),
                       capture_output=True, text=True, stdin=subprocess.DEVNULL)
    warns = [l for l in (r.stdout + r.stderr).splitlines()
             if (l.startswith(("⚠", "✗")) or "not granted" in l) and "cost ceiling $0" not in l]
    if warns:
        fail("load check:\n  " + "\n  ".join(warns[:10]))
    ok("load check: no case warning")


def check_pilot(arm, sent, case, flags, batch):
    out = os.path.join(batch, "pilot.json")
    before = eval_dirs()
    with tempfile.TemporaryFile("w+", errors="replace") as output:
        rc = launch("preflight", eval_cmd(sent, flags, ["--case", case, "--runs", "1", "--keep-temp",
                                                       "--max-cost-usd", "1", "--json", out]), output)
        output.seek(0)
        said = "\n  ".join(output.read().strip().splitlines()[-10:])
    res = read_result(out)
    if res is None:
        keep_unscored(eval_dirs() - before, batch, "no readable result", "no-result")
        if not os.listdir(batch):
            os.rmdir(batch)
        fail(f"pilot produced no result (exit {rc}; case {case!r} exists?). claude's last lines:\n  {said}")
    print(f"ab-test-instructions preflight: pilot result: {out}")
    runs = [(c["name"], r) for c in res["cases"] for r in c["arms"].get("with", [])]
    case_name, run = runs[0] if runs else (case, {})
    trace, events = run.get("tracePath"), []
    if trace and os.path.exists(trace):
        root = run_root(trace)
        copy = keep_run(trace, batch, case_name, "with", 0)
        if copy:
            remove_kept(root)
        trace = copy or trace
        events = read_events(trace)
        print(f"ab-test-instructions preflight: pilot trace: {trace}\n"
              f"--- end of the pilot's reply ---\n{last_reply(events)}\n---")
    else:
        keep_unscored(eval_dirs() - before, batch, "the pilot's result names no trace", "not-in-result")
    if rc == 130:
        fail("pilot interrupted")
    if res.get("partial"):
        fail(f"pilot left a partial result (exit {rc}): usual cause, the $1 cap")
    if not runs:
        fail(f"pilot ran no case named {case!r}")
    if run.get("error"):
        fail(f"pilot run error: {run['error']}")
    if not events:
        fail("pilot left no readable trace")
    use = summarize(trace)
    check_session(arm, events, use, root)
    print(f"ab-test-instructions preflight: pilot cost ${run['costUsd']:.4f}; skills called: {use['skills']}")
    return {"case": case_name, "trace": trace, "cost_usd": run["costUsd"],
            "claude_version": res.get("claudeVersion"), "date": now(), "failed": None}


def check_session(arm, events, use, root):
    """Refuse a pilot whose session, run under `root`, was not the arm alone with a
    working setup. `use`: its `summarize`."""
    name = arm_name(arm)
    init = next((e for e in events if e.get("subtype") == "init"), None)
    if not init:
        fail("no init event in trace")
    want = {os.path.basename(os.path.dirname(p))
            for p in glob.glob(os.path.join(arm, "skills", "*", "SKILL.md"))}
    have = {s.split(":", 1)[1] for s in init.get("skills", []) if s.startswith(name + ":")}
    if want - have:
        fail(f"arm skills missing from roster: {sorted(want - have)}")
    ok(f"{len(want)} arm skills in roster")
    # The run's own auto-memory dir sits in its temp config: not foreign.
    for key in ("memory_paths", "additional_directories"):
        val = init.get(key) or {}
        paths = val.values() if isinstance(val, dict) else val
        foreign = [p for p in paths if not str(p).startswith(root)]
        if foreign:
            fail(f"foreign context loaded ({key}): {foreign}")
    ok("no foreign memory or extra dir")

    # plugin eval scores an unwritable workspace as low scores, not as an error.
    if any(c.get("type") == "tool_result" and "Read-only file system" in str(c.get("content"))
           for e in events if e.get("type") == "user" for c in blocks(e)):
        fail("pilot hit 'Read-only file system': the run's workspace is not writable "
             f"(eval root {root}; see move_tmpdir)")
    ok("workspace writable")
    if use["denials"]:
        fail(f"permission denials: {use['denials']}")
    ok("no permission denial")
    if use["ungranted"]:
        print(f"ab-test-instructions preflight: WARN pilot called ungranted tools {sorted(set(use['ungranted']))}: "
              "grant them, or confirm the case does not need them")


def preflight(args):
    if len(args) < 2:
        usage()
    arm, case, flags = args[0], args[1], args[2:]
    for bad in ("--runs", "--case", "--max-cost-usd", "--second-judge", "--deciding"):
        if has_flag(flags, bad):
            fail(f"{bad} is not a flag of preflight; pass case flags only")
    traces, flags = take_traces(flags)
    check_traces("preflight", traces, arm)
    names = [n for n in case_names(arm) if case_matches(case, n)]
    if len(names) != 1:
        fail(f"a pilot takes exactly one case, {case!r} matches {len(names)}: {', '.join(names)}")
    check_requests("preflight", arm, names)
    state = pilot_state(arm, flags)
    move_tmpdir()
    check_sandbox(flags)
    check_scaffolds(arm)
    check_load(arm, flags)
    with ready_arm("preflight", arm, names[0], flags) as sent:
        warn_no_scanner("preflight")
        batch = new_batch("preflight", traces, arm, "pilot")
        try:
            pilot = check_pilot(arm, sent, case, flags, batch)
        except (SystemExit, Exception) as e:
            write_receipt(traces, arm, state, {"case": names[0], "trace": None, "cost_usd": None,
                                               "date": now(), "failed": (str(e) or repr(e))[:500]})
            report_secrets("preflight", [batch])
            raise
        finally:
            keep_reports("preflight", arm, sent)
    write_receipt(traces, arm, state, pilot)
    report_secrets("preflight", [batch])
    print("ab-test-instructions preflight: all checks passed")


# count: the agent runs a launch would make. A load at $0 lists no case, so the
# script counts them, as seen with loads on Claude Code 2.1.357.

SKIPPED_DIRS = {".git", "node_modules", "results", "mocks"}
SINGLE_FLAGS = ("--case", "--runs", "--expect-runs", "--ablation", "--max-cost-usd", "--model")


def parse_flags(flags):
    """{name: [values]}, for `--x a b`, `--x=a` and a repeated `--x`."""
    out, cur = {}, None
    for f in flags:
        if f.startswith("-"):
            name, eq, v = f.partition("=")
            cur = out.setdefault(name, [])
            if eq:
                cur.append(v)
        elif cur is not None:
            cur.append(f)
    return out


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


def check_deciding(arm, picked, deciding):
    """Refuse, before paying, a deciding check that the launched cases do not have. A check
    has the name of its file, or one written there or in case.yaml. YAML has many ways to write a
    name: any found after `name:` is accepted. `run` warns later of one without verdict."""
    if not deciding:
        return
    files, written = set(), []
    for case, d in find_cases(arm):
        if case not in picked:
            continue
        for path in filter(os.path.isfile, glob.glob(os.path.join(glob.escape(d), "graders", "*"))):
            with open(path, encoding="utf-8-sig", errors="replace") as f:
                written.append((case, frontmatter(f.read())))
            files.add(f"{case}/{os.path.splitext(os.path.basename(path))[0]}")
        path = os.path.join(d, "case.yaml")
        if os.path.isfile(path):
            with open(path, encoding="utf-8-sig", errors="replace") as f:
                listed = re.split(r"""^["']?graders["']?[ \t]*:""", f.read(), maxsplit=1, flags=re.M)[1:]
            # Up to the next key of the case: a comment may start its line.
            written += [(case, re.split(r"^[^\s#-]", text, maxsplit=1, flags=re.M)[0] if text[:1] == "\n" else text)
                        for text in listed]
    written = [(case, " ".join(text.replace("''", "'").split())) for case, text in written]

    def known(name):
        return name in files or any(
            name.startswith(case + "/") and re.search(
                r"""\bname["']?\s*:\s*(?:[>|][+-]?\s*)?["']?""" + re.escape(name[len(case) + 1:]) + r"(?![\w-])", text)
            for case, text in written)

    unknown = sorted(name for name in deciding if not known(name))
    if unknown:
        die("run", f"--deciding {', '.join(unknown)}: no such check in the cases of this launch. "
                   f"Check files: {', '.join(sorted(files)) or 'none'}")


def case_matches(pattern, name):
    """--case: whole name, case-sensitive; only * and ? are wildcards; "" is all."""
    regex = re.escape(pattern).replace(r"\*", ".*").replace(r"\?", ".")
    return not pattern or bool(re.fullmatch(regex, name, re.S))


def positive_int(opts, name, why):
    v = opts.get(name)
    if not v:
        die("run", f"set {name} N: {why}")
    if not re.fullmatch(r"[1-9][0-9]*", v[0]):
        die("run", f"{name} {v[0]!r}: a whole number above 0")
    return int(v[0])


def check_count(arm, flags):
    """Refuse unless --expect-runs is what the launch would make; returns
    (that count, the case names, flags without --expect-runs)."""
    opts = parse_flags(flags)
    for name in ("--tag", "--eval-dir"):
        if name in opts:
            die("run", f"{name}: this script cannot count its cases; filter with --case")
    with open(os.path.join(arm, ".claude-plugin", "plugin.json")) as f:
        manifest = json.load(f)
    if "evals" in manifest or "evals" in (manifest.get("experimental") or {}):
        die("run", "plugin.json sets its own evals dir: this script cannot count its cases")
    for name in SINGLE_FLAGS:
        n = sum(f.split("=")[0] == name for f in flags)
        if n > 1:
            hint = "; select several cases with one glob, e.g. --case 'top-*'" if name == "--case" else ""
            die("run", f"{name} given {n} times: plugin eval keeps only the last{hint}")
        if n and len(opts[name]) != 1:
            die("run", f"{name} takes one value, got {opts[name]}")
    runs = positive_int(opts, "--runs", "each case's own `runs` may differ from what you announced")
    if "--expect-runs" not in opts:
        die("run", "set --expect-runs N: the agent runs you announced (cases x runs x arms)")
    ablation = opts.get("--ablation", ["none"])[0]
    if ablation not in ("none", "with-without"):
        die("run", f"--ablation {ablation!r}: none or with-without")
    arms = 2 if ablation == "with-without" else 1
    names, pattern = case_names(arm), opts.get("--case", [""])[0]
    picked = [n for n in names if case_matches(pattern, n)]
    if not picked:
        die("run", f"--case {pattern!r} matches no case (wildcards: * and ? only); "
                   f"cases: {', '.join(names) or 'none'}")
    total = len(picked) * runs * arms
    s = lambda n, word: f"{n} {word}{'' if n == 1 else 's'}"
    plan = (f"{s(len(picked), 'case')} x {s(runs, 'run')} x {s(arms, 'arm')} = {total}: "
            f"{', '.join(picked)}")
    if opts["--expect-runs"][0] != str(total):
        die("run", f"--expect-runs {opts['--expect-runs'][0]}, but this would launch {plan}")
    if ablation == "with-without" and has_claude_md(arm):
        die("run", "--ablation with-without: the runs without the plugin would receive the CLAUDE.md too, since it is in the "
                   "request. Build a second arm without --claude-md, and run both")
    print(f"ab-test-instructions run: {plan}", flush=True)
    return total, picked, take_flag(flags, "--expect-runs")[1]


def dollars(cmd, flags):
    """The value of --max-cost-usd."""
    given = parse_flags(flags).get("--max-cost-usd") or [""]
    if len(given) != 1 or not re.fullmatch(r"\d+(\.\d*)?|\.\d+", given[0]):
        die(cmd, f"--max-cost-usd {' '.join(given)!r}: a number of dollars")
    return float(given[0])


def check_gap(expected, res, out):
    """After the run: say it loudly when the result `res`, read from `out`, holds another count."""
    partial = res.get("partial")
    got = sum(len(runs) for c in res["cases"] for runs in c["arms"].values())
    if got == expected:
        return False
    print(f"ab-test-instructions run: WARNING expected {expected} runs, {got} in {out}"
          f"{' (marked partial)' if partial else ''}. Usual cause: the cost cap stopped the run. "
          "The result is kept, but its scores do not cover the announced runs.", file=sys.stderr)
    return True


# run: fixed flags so every arm of a batch runs alike.

def run(args):
    if len(args) < 2:
        usage()
    arm, out = args[:2]
    traces, flags = take_traces(args[2:])
    if not os.path.isdir(os.path.join(arm, ".claude-plugin")):
        die("run", f"{arm} is not a plugin dir")
    for taken in (out, summary_path(out)):
        if os.path.lexists(taken):
            die("run", f"{taken} exists: use a new batch dir")
    if not has_flag(flags, "--max-cost-usd"):
        die("run", "set --max-cost-usd for a paid run")
    second, flags = take_flag(flags, "--second-judge")
    deciding, flags = take_deciding("run", flags)
    expected, picked, flags = check_count(arm, flags)
    check_deciding(arm, picked, deciding)
    check_requests("run", arm, picked)
    if not has_flag(flags, "--ablation"):
        flags += ["--ablation", "none"]  # arm vs arm, compared by `compare`
    cap = dollars("run", flags)
    check_traces("run", traces, arm)
    check_receipt(arm, flags, traces, picked)
    warn_no_scanner("run")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    move_tmpdir()
    before = eval_dirs()

    with ready_arm("run", arm, picked[0], flags) as sent:
        batch = new_batch("run", traces, arm, "run")
        rc = launch("run", ["claude", "plugin", "eval", sent, *flags, "--keep-temp", "--trust-plugin",
                            "--no-publish", "--json", out])
        keep_reports("run", arm, sent)
    res = read_result(out)
    gap, traced = False, True
    if res is not None:
        traced = write_summaries(out, batch, (parse_flags(flags).get("--judge-model") or ["haiku"])[-1])
        gap = check_gap(expected, res, out)
    else:
        keep_unscored(eval_dirs() - before, batch, "no result file, or an unreadable one: no score", "no-result")
    left = eval_dirs() - before
    if left and (gap or not traced):
        keep_unscored(left, batch, "runs the result leaves out", "not-in-result")
    if not os.listdir(batch):
        os.rmdir(batch)
    if res is not None:
        try:
            for check in mark_deciding(out, deciding):
                print(f"ab-test-instructions run: WARNING no verdict on the deciding check {check}", file=sys.stderr)
        except Exception as e:  # the paid run's result must stay usable
            print(f"ab-test-instructions run: WARNING deciding checks not noted: {e!r}. "
                  f"`ab-test-instructions.py regrade {out} --max-cost-usd X --deciding CASE/CHECK`", file=sys.stderr)
        if second != "none":
            read_again("run", out, second, cap - (res.get("costUsd") or 0), stopped=rc == 130)
        print_verdicts_read("run", read_summary(out))
    report_secrets("run", [batch, out, summary_path(out)])
    sys.exit(rc if res is not None and not gap else rc or 1)


# The second judge: Haiku fails good replies and passes some bad ones; Sonnet corrects most
# (docs/evidence/2026-12-30-stronger-judge in the claude-casebook repository).

SECOND_JUDGE = "claude-sonnet-5-6"
# Kept aside per verdict on Sonnet 5.6, for three votes: $0.0076 measured on ordinary
# replies, up to $3.5 per million characters on texts of 3,900 (reply and check).
VERDICT_USD, CHARACTER_USD = 0.008, 0.0000035
PRICES = {"haiku": 1, "sonnet": 1, "opus": 2}  # against Sonnet, 2026-12-10; 4 for any other


def same_model(a, b):
    """True when two names, each a full id or a short name like "sonnet", may be one model."""
    a, b = bare_id(a), bare_id(b)
    return a == b or a in b.split("-") or b in a.split("-")


def estimate(todo, judge):
    """The price of reading the verdicts `todo` of `verdicts_to_read` again, on the high side."""
    price = next((p for name, p in PRICES.items() if name in judge.split("-")), 4)
    return price * sum(VERDICT_USD + CHARACTER_USD * len(check + text) for _, check, text in todo)


def text_judged(trace, focus, evidence):
    """What the judge read in a kept run: its last message, or the file its check names.
    `evidence`: the start of that text, stored in the result. Raises ValueError."""
    if focus == "last_message":
        said = [e["result"] for e in read_events(trace)
                if e.get("type") == "result" and isinstance(e.get("result"), str)]
        text = said[-1] if said else ""
    elif isinstance(focus, dict) and focus.get("source") == "file":
        files = os.path.realpath(os.path.join(os.path.dirname(trace), "files"))
        path = os.path.realpath(os.path.join(files, str(focus.get("path"))))
        if not under(path, files) or not os.path.isfile(path):
            raise ValueError(f"{focus.get('path')} is not in the kept files")
        with open(path, encoding="utf-8", errors="replace", newline="") as f:
            text = f.read()
    else:
        raise ValueError(f"cannot find what the judge read: focus {focus!r}")
    if not text.strip():
        raise ValueError("the judge read an empty text")
    start, whole = (evidence or "").strip()[:300], len(evidence or "") < 300
    if start and not (text.strip() == start if whole else text.strip().startswith(start)):
        raise ValueError("the kept text is not the text the judge read")
    return text


def verdicts_to_read(res, rows):
    """([(verdict, text of its check, text judged)], [why another cannot be read again]), for
    those of `to_read` without a second verdict."""
    todo, lost = [], []
    cases = {c["name"]: c for c in res["cases"]}
    for row in rows:
        for verdict in to_read(row):
            if verdict.get("second"):
                continue
            try:
                case = cases[row["case"]]
                config = next(g for g in case.get("graders") or [] if g["name"] == verdict["check"])["config"]
                graded = next(g for g in case["arms"][row["arm"]][row["run"]]["graders"] if g["name"] == verdict["check"])
                if not row["trace"] or not os.path.exists(row["trace"]):
                    raise ValueError("its trace is gone")
                todo.append((verdict, config["criteria"], text_judged(row["trace"], config.get("focus"), graded.get("evidence"))))
            except (LookupError, StopIteration, TypeError, ValueError, OSError) as e:
                why = str(e) if isinstance(e, ValueError) else "its check or its text cannot be read"
                lost.append(f"{row['case']} {row['arm']}-{row['run']}, {verdict['check']}: {why}")
    return todo, lost


def read_again(cmd, out, named, left, stopped=False):
    """Have the second judge, `named` or else SECOND_JUDGE, read what `verdicts_to_read` finds
    in the result `out`, for about `left` dollars at most, and add its verdicts to
    the summary. True when none is left."""
    rows, judge = read_summary(out), named or SECOND_JUDGE
    first = (rows[0].get("judge") if rows else None) or "haiku"
    todo, lost = verdicts_to_read(read_result(out), rows)
    again = f"`ab-test-instructions.py regrade {out} --max-cost-usd X"
    again += "`" if judge == SECOND_JUDGE else f" --second-judge {judge}`"
    price = estimate(todo, judge)
    # Read again by the same judge or a weaker one, a FAIL gets a second chance by luck.
    if todo and not named and "haiku" not in first.split("-"):
        lost.append(f"the judge was {first}, not Haiku: name a stronger one with `--second-judge`")
    elif todo and same_model(judge, first):
        lost.append(f"they would be read by the same judge, {first}")
    elif todo and (stopped or STOPPED):
        lost.append(f"interrupted. {again}")
    elif todo and left < price:
        lost.append(f"{len(todo)} to read for about ${price:.3f}, ${max(left, 0):.3f} left: {again}")
    elif todo:
        try:
            cost, missing = second_verdicts(cmd, todo, judge, left, again)
            rows[0]["second_judge_usd"] = rows[0].get("second_judge_usd", 0) + cost  # one launch for all rows
            lost += missing
        except Exception as e:  # the paid run's result must stay usable
            lost.append(f"the second judge failed: {e!r}. {again}")
        write_rows(out, rows)
    for why in lost:
        print(f"ab-test-instructions {cmd}: WARNING verdict not read again: {why}", file=sys.stderr)
    return not lost


def second_verdicts(cmd, todo, judge, left, again):
    """One launch for all of `todo`: sets the `second` of each. Returns (its cost, [why some
    have none])."""
    with tempfile.TemporaryDirectory(prefix="ab-test-grade-") as tmp:
        items = []
        for i, (_, check, text) in enumerate(todo):
            path = os.path.join(tmp, f"{i}.md")
            with open(path, "w", encoding="utf-8", errors="replace", newline="") as f:
                f.write(text)
            items.append((check, path))
        print(f"ab-test-instructions {cmd}: {judge} reads {len(todo)} verdict{'s' if todo[1:] else ''} again", flush=True)
        rc, res = launch_judge(cmd, tmp, items, judge, 1, f"{left:.4f}")
    if res is None:
        return 0, [f"no result from {judge} (exit {rc}), cost unknown. {again}"]
    cost, errors = res.get("costUsd") or 0, run_errors(res)
    verdicts, missing = read_verdicts(res, {reply_name(i): (i, None) for i in range(len(todo))}, 1)
    print(f"ab-test-instructions {cmd}: second judge ${cost:.3f}")
    if errors:
        return cost, [f"no verdict kept, run error: {'; '.join(errors)}. {again}"]
    for v in verdicts:
        todo[v["reply"]][0]["second"] = {"judge": judge, "passed": v["verdict"] == "PASS",
                                         "votes": [x == "PASS" for x in v["votes"]]}
    return cost, [f"no verdict from {judge} for {len(missing)} of {len(todo)}. {again}"] if missing else []


def regrade(args):
    if not args or args[0].startswith("-"):
        usage()
    out, flags = args[0], args[1:]
    deciding, flags = take_deciding("regrade", flags)
    opts = parse_flags(flags)
    unknown = [f for f in opts if f not in ("--max-cost-usd", "--second-judge")]
    if unknown:
        die("regrade", f"unknown flag {', '.join(unknown)}")
    left = dollars("regrade", flags)
    named = take_flag(flags, "--second-judge")[0]
    judge = named or SECOND_JUDGE
    if read_result(out) is None or not os.path.exists(summary_path(out)):
        die("regrade", f"{out}: no readable result of `run`, or no {summary_path(out)} beside it")
    if not all("judge_fails" in row for row in read_summary(out)):
        die("regrade", f"{summary_path(out)} comes from an older version, which did not list the FAILs of the judge: "
                       "read them yourself, or have `grade` read them")
    others = {f["second"]["judge"] for row in read_summary(out) for f in to_read(row) if f.get("second")} - {judge}
    if others:
        die("regrade", f"{', '.join(others)} already read verdicts of {out}: keep the same second judge")
    known = {f"{c['name']}/{g.get('name')}" for c in read_result(out)["cases"] for runs in c["arms"].values()
             for r in runs for g in r.get("graders") or []}
    if deciding - known:
        die("regrade", f"--deciding {', '.join(sorted(deciding - known))}: no such check in {out}")
    mark_deciding(out, deciding)
    move_tmpdir()
    whole = read_again("regrade", out, named, left)
    print_verdicts_read("regrade", read_summary(out))
    sys.exit(0 if whole else 1)


def count_second_verdicts(d, rows):
    """Replace, in the result `d`, each verdict that the second judge read by its own, in `rows`.
    Marks each FAIL of the judge, and each PASS on a deciding check: `first`, that verdict."""
    listed = {(row["case"], row["arm"], row["run"], v["check"]): v.get("second")
              for row in rows or [] if "judge_fails" in row for v in to_read(row)}
    for c in d["cases"]:
        for arm, runs in c["arms"].items():
            for i, r in enumerate(runs):
                graders, changed = r.get("graders") or [], False
                for g in graders:
                    key = (c["name"], arm, i, g["name"])
                    if judge_votes(g) and (not g["passed"] or key in listed):
                        g["first"], g["second"] = g["passed"], listed.get(key)
                        if g["second"]:
                            g["passed"] = g["second"]["passed"]
                        changed |= g["passed"] != g["first"] and g.get("scored", True)
                scored = [g for g in graders if g.get("scored", True)]
                total = sum(g.get("weight", 1) for g in scored)
                if total and r.get("score") is not None and changed:
                    r["score"] = sum(g.get("weight", 1) for g in scored if g["passed"]) / total


def judge_warnings(arms, summaries):
    """Warnings on the verdicts that the second judge should have read and did not, on arms
    that it did not read alike, and on arms read by different second judges."""
    marked = {l: [g for case in c.values() for r in case["runs"] for g in r.get("graders") or [] if "first" in g]
              for l, _, c in arms}
    judges = {l: {g["second"]["judge"] for g in gs if g["second"]} for l, gs in marked.items()}
    out = []
    for first, what in ((False, "FAILs of the judge"), (True, "PASSes of the judge on the deciding checks")):
        left = {l: sum(g["first"] == first and not g["second"] for g in gs) for l, gs in marked.items()}
        if any(left.values()):
            out.append(f"WARNING {what} not read again by a second judge, counted as they are ("
                       + ", ".join(f"{l}: {n}" for l, n in left.items() if n) + "): run `regrade` on these results; if the first judge was not Haiku, name a stronger one with `--second-judge`")
    if len(set().union(*judges.values())) > 1:
        out.append("WARNING second judges differ: " + ", ".join(f"{l}: {' + '.join(sorted(j))}" for l, j in judges.items() if j))
    # An arm whose PASSes alone are read again can only lose some: the gap would be biased.
    named = {l: {f"{row['case']}/{check}" for row in rows or [] for check in row.get("deciding", [])}
             for (l, _, _), rows in zip(arms, summaries)}
    if len({frozenset(x) for x in named.values()}) > 1:
        out.append("WARNING deciding checks differ, so the PASSes were not read again alike ("
                   + ", ".join(f"{l}: {' + '.join(sorted(x)) or 'none'}" for l, x in named.items())
                   + "): run `regrade --deciding CASE/CHECK` on the results that lack one")
    elif not any(named.values()) and any(judge_votes(g) and g.get("first", g["passed"]) for _, _, c in arms for case in c.values()
                                         for r in case["runs"] for g in r.get("graders") or []):
        out.append("WARNING no deciding check named to `run`, so no PASS of the judge was read a second time: if this comparison decides, "
                   "run `regrade --deciding CASE/CHECK` on every result")
    return out


# compare

def load(path):
    with open(path) as f:
        d = json.load(f)
    count_second_verdicts(d, read_summary(path))
    cases = {}
    for c in d["cases"]:
        runs = c["arms"].get("with", [])
        # Denominator = all runs: an errored run (no grader result) is a fail.
        names = {g["name"] for r in runs for g in r.get("graders", [])}
        graders = {g: (sum(any(x["name"] == g and x["passed"] for x in r.get("graders", []))
                           for r in runs), len(runs)) for g in names}
        # What each grader checks; an older result may list names only, in its runs.
        definitions = {g["name"]: g for g in c.get("graders") or []} or {g: None for g in names}
        cases[c["name"]] = {"graders": graders, "definitions": definitions, "runs": runs,
                            "model": c.get("model")}
    return os.path.splitext(os.path.basename(path))[0], d, cases


def ablation(d):
    """The --ablation mode of a result; one without `suite` shows it by its arms."""
    mode = (d.get("suite") or {}).get("ablation")
    return mode or ("with-without" if any("without" in c["arms"] for c in d["cases"]) else "none")


def check_alike(arms):
    """The case names of `load`ed arms; refuses arms whose scores do not count the same thing."""
    names = sorted(set().union(*(a[2] for a in arms)))
    missing = [(l, n) for l, _, c in arms for n in names if n not in c]
    if missing:
        die("compare", f"cases missing from an arm: {missing[:5]}")
    modes = [ablation(d) for _, d, _ in arms]
    if len(set(modes)) > 1:
        die("compare", "--ablation differs, so the scores do not count the same graders: "
                       + ", ".join(f"{a[0]}: {m}" for a, m in zip(arms, modes)))
    for n in names:
        defs = [(l, c[n]["definitions"]) for l, _, c in arms if c[n]["definitions"]]
        for l, other in defs[1:]:
            first = defs[0][1]
            changed = sorted(g for g in {*first, *other} if g not in first or g not in other
                             or (first[g] and other[g] and first[g] != other[g]))
            if changed:
                die("compare", f"case {n}: graders differ between {defs[0][0]} and {l}: {', '.join(changed)}. "
                               "Run both arms with the same graders")
    return names


def read_summary(path):
    """The rows `run` wrote beside a result, None without them."""
    if not os.path.exists(summary_path(path)):
        return None
    with open(summary_path(path)) as f:
        return [json.loads(line) for line in f if line.strip()]


def models_by_case(d, cases, rows):
    """{case: (models, sure)} of an arm. Sure: read in the traces by `run`. Else the
    model asked for, --model first as it replaces the case's: it may be an alias."""
    override = (d.get("suite") or {}).get("modelOverride")
    found = {}
    for name, case in cases.items():
        ran = {m for r in rows or [] if r.get("case") == name and r.get("arm") == "with"
               for m in r.get("models") or []}
        asked = override or case["model"]
        found[name] = (ran, True) if ran else ({bare_id(asked)} if asked else set(), False)
    return found


def model_label(models, sure):
    return " + ".join(sorted(models)) + ("" if sure else " (requested)") if models else "unknown"


def model_warnings(labels, arms_models, names):
    """Warnings on the cases whose arms ran, or may have run, on different models."""
    differ, unsure = [], []
    for n in names:
        found = [m[n] for m in arms_models]
        # A full id can be compared. An alias like "opus" cannot, even with itself:
        # the model it names changes over time.
        known = [frozenset(models) for models, sure in found
                 if models and (sure or all(m.startswith("claude-") for m in models))]
        if len(known) == len(found) and len(set(known)) == 1:
            continue
        kind = differ if len(set(known)) > 1 else unsure
        kind.append(f"{n}: " + ", ".join(f"{l} {model_label(*m)}" for l, m in zip(labels, found)))
    return ([f"WARNING models differ, so the gap includes the effect of the model ({'; '.join(differ)})"]
            if differ else []) + (
           [f"WARNING cannot tell whether the arms ran on the same model ({'; '.join(unsure)})"]
            if unsure else [])


def grader_table(arms, labels, names):
    """Passes/runs per case and grader, then per arm."""
    lines = ["| Case | Grader | " + " | ".join(labels) + " |",
             "|---|---|" + "---|" * len(labels)]
    totals = {l: [0, 0] for l in labels}
    for n in names:
        for g in sorted(set().union(*(c[n]["graders"] for _, _, c in arms))):
            cells = []
            for l, _, c in arms:
                p, k = c[n]["graders"].get(g, (0, 0))
                totals[l][0] += p
                totals[l][1] += k
                cells.append(f"{p}/{k}")
            lines.append(f"| {n} | {g} | " + " | ".join(cells) + " |")
    lines.append("| **all** | | " + " | ".join(f"**{p}/{k}**" for p, k in totals.values()) + " |")
    return lines


def arm_table(arms, summaries, arms_models):
    """One row per arm: its errors, denials, score, cost, judge, model and version."""
    lines = ["| Arm | Runs | Errors | Runs with a denial or ungranted tool | Mean score | Cost (USD) | Split judge votes "
             "| FAILs overturned | PASSes overturned | Model | Claude Code |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for (l, d, c), rows, models in zip(arms, summaries, arms_models):
        runs = [r for v in c.values() for r in v["runs"]]
        errs = sum(1 for r in runs if r.get("error"))
        scores = [r["score"] for r in runs if r.get("score") is not None]
        mean = sum(scores) / len(scores) if scores else 0
        votes = [v for r in runs for v in map(judge_votes, r.get("graders") or []) if v]
        split = f"{sum(len(set(v)) > 1 for v in votes)}/{len(votes)}" if votes else "n/a"
        read = [g for r in runs for g in r.get("graders") or [] if "first" in g]
        turned = lambda first: (f"{sum(g['passed'] != first for g in read if g['first'] == first)}"
                                f"/{sum(g['first'] == first for g in read)}")
        fails = turned(False) if votes else "n/a"
        passes = turned(True) if any(row.get("deciding") for row in rows or []) else "n/a"
        cost = d["costUsd"] + sum(row.get("second_judge_usd", 0) for row in rows or [])
        # Denials live in the traces: read `run`'s summary when present. Its rows
        # cover both arms of a with-without result; `Runs` counts `with` alone.
        denied = "n/a"
        if rows is not None:
            denied = sum(1 for r in rows if r.get("arm") == "with" and (r.get("denials") or r.get("ungranted")))
        model = ", ".join(sorted({model_label(*m) for m in models.values()}))
        lines.append(f"| {l} | {len(runs)} | {errs} | {denied} | {mean:.2f} | {cost:.2f} | {split} "
                     f"| {fails} | {passes} | {model} | {d.get('claudeVersion') or 'unknown'} |")
    return lines


def fisher(a, b, n):
    """Two-sided p-value of Fisher's exact test: `a` passes of n runs against `b` of n."""
    ways = [math.comb(n, x) * math.comb(n, a + b - x) for x in range(max(0, a + b - n), min(n, a + b) + 1)]
    return sum(w for w in ways if w <= math.comb(n, a) * math.comb(n, b)) / math.comb(2 * n, a + b)


# Runs per arm at each look of a series -> its name, its threshold with one deciding check.
# False alarms of the two looks: docs/evidence/2026-12-29-evidence-threshold/ of the repository.
LOOKS = {5: ("first look", .01), 15: ("second and last look", .05)}
LUCK = ("The p-value is the chance of a gap at least this large if the change did nothing. It covers luck only, "
        "not a judge that is wrong nor arms set up differently.")


def show_p(p, threshold):
    """More digits next to the threshold: 0.0502 must not read as 0.05."""
    if threshold and abs(p - threshold) < .001:
        return f"{p:.4f}"
    return "under 0.001" if p < .001 else f"{p:.3f}" if p < .1 else f"{p:.2f}"


def no_verdict(run, check, definition):
    """True when nothing graded `check` in this run. `claude plugin eval` stores a check that it
    skipped, or that crashed, as failed."""
    g = next((g for g in run.get("graders") or [] if g.get("name") == check), None)
    return (g is None or re.match("skipped:|grader threw:", g.get("explanation") or "") is not None
            or ((definition or {}).get("type") == "llm" and not judge_votes(g)))


def decide(arms, deciding):
    """(lines of the report, warnings) on the checks `deciding`, "CASE/CHECK", of two arms."""
    if len(arms) != 2:
        die("compare", f"--deciding compares two arms, got {len(arms)}: {', '.join(a[0] for a in arms)}")
    checks = {f"{n}/{g}": (n, g) for _, _, c in arms for n, case in c.items() for g in {*case["graders"], *case["definitions"]}}
    unknown = sorted(deciding - set(checks))
    if unknown:
        die("compare", f"--deciding {', '.join(unknown)}: no such check in these results. Checks: {', '.join(sorted(checks))}")
    labels = [a[0] for a in arms]
    lines = [f"| Deciding check | {labels[0]} | {labels[1]} | p-value | Threshold | Runs per arm | Conclusion |", "|---|---|---|---|---|---|---|"]
    warnings = []
    for name in sorted(deciding):
        case, check = checks[name]
        n = len(arms[0][2][case]["runs"])  # as many in the other arm: check_runs
        x, y = (c[case]["graders"].get(check, (0, n))[0] for _, _, c in arms)
        p, (look, threshold) = fisher(x, y, n), LOOKS.get(n, (None, None))
        if not look:
            said = f"no conclusion: the procedure looks at {' and '.join(map(str, LOOKS))} runs per arm only"
        else:
            threshold /= len(deciding)
            said = (f"clear gap: {labels[x < y]} passes more often" if p < threshold else
                    f"no clear gap yet: go on to {max(LOOKS)} runs per arm" if n < max(LOOKS) else
                    "no gap seen, which does not show that there is none")
        lines.append(f"| {name} | {x}/{n} | {y}/{n} | {show_p(p, threshold)} | {f'{threshold:.3g}' if look else 'none'} "
                     f"| {n}{f' ({look})' if look else ''} | {said} |")
        silent = {l: sum(no_verdict(r, check, c[case]["definitions"].get(check)) for r in c[case]["runs"]) for l, _, c in arms}
        if any(silent.values()):
            warnings.append(f"WARNING runs without a verdict on the deciding check {name}, counted as FAILs ("
                            + ", ".join(f"{l}: {k}" for l, k in silent.items() if k)
                            + "): they alone can make a gap, so read why before you conclude")
    return ["", *lines, "", LUCK], warnings


def check_runs(arms, names):
    """Refuse arms with different numbers of runs of a case."""
    odd = [f"{n}: " + ", ".join(f"{l} {len(c[n]['runs'])}" for l, _, c in arms)
           for n in names if len({len(c[n]["runs"]) for _, _, c in arms}) > 1]
    if odd:
        die("compare", f"the arms have different numbers of runs ({'; '.join(odd)}): give as many of each, every stage included")


def add_up(files, names):
    """One arm from the `load`ed results of its stages."""
    cases = {}
    for n in names:
        parts = [c[n] for _, _, c in files]
        runs = [r for part in parts for r in part["runs"]]
        graders = {g: (sum(part["graders"].get(g, (0, 0))[0] for part in parts), len(runs)) for part in parts for g in part["graders"]}
        cases[n] = {**parts[0], "graders": graders, "runs": runs}
    versions = sorted({d.get("claudeVersion") or "unknown" for _, d, _ in files})
    return {"costUsd": sum(d["costUsd"] for _, d, _ in files), "claudeVersion": " + ".join(versions)}, cases


def compare(args):
    """Files of the same name are the stages of one arm. Only a deciding check gets a p-value."""
    deciding, args = take_deciding("compare", args)
    unknown = [a for a in args if a.startswith("-")]
    if unknown:
        die("compare", f"unknown flag {', '.join(unknown)}")
    if len(args) < 3:
        usage()
    out, paths = args[0], args[1:]
    if os.path.exists(out):
        die("compare", f"{out} exists: write a new file")
    real = [os.path.realpath(p) for p in paths]
    twice = sorted({p for p, r in zip(paths, real) if real.count(r) > 1})
    if twice:
        die("compare", f"file given twice: {', '.join(twice)}")
    files = [load(p) for p in paths]
    copies = [f"{p} and {q}" for i, p in enumerate(paths) for j, q in enumerate(paths[:i])
              if files[i][0] == files[j][0] and filecmp.cmp(p, q, shallow=False)]
    if copies:
        die("compare", f"runs given twice, copies of one file: {', '.join(copies)}")
    labels = list(dict.fromkeys(f[0] for f in files))
    if len(labels) < 2:
        die("compare", f"only one arm, {labels[0]}: files of the same name are added up as its stages. Give each arm its own name")
    stages = {l: [i for i, f in enumerate(files) if f[0] == l] for l in labels}
    # Checked file by file, so that a warning names the stage at fault.
    files = [(l if len(stages[l]) == 1 else p, d, c) for p, (l, d, c) in zip(paths, files)]
    names = check_alike(files)
    unstored = [l for l, _, c in files if not all(any(c[n]["definitions"].values()) for n in names)]
    warnings = ([f"WARNING grader texts not stored in {', '.join(unstored)}: only their names were compared"]
                if unstored else [])
    summaries = [read_summary(p) for p in paths]
    models = [models_by_case(d, c, rows) for (_, d, c), rows in zip(files, summaries)]
    warnings += model_warnings([f[0] for f in files], models, names) + judge_warnings(files, summaries)

    arms = [(l, *add_up([files[i] for i in stages[l]], names)) for l in labels]
    check_runs(arms, names)
    arms_rows = []
    for l, d, _ in arms:
        found = [summaries[i] for i in stages[l]]
        whole = all(rows is not None for rows in found)
        arms_rows.append([row for rows in found for row in rows] if whole else None)
        if not whole:  # `arm_table` adds the second judge's price from the rows
            d["costUsd"] += sum(row.get("second_judge_usd", 0) for rows in found for row in rows or [])
    arms_models = [{n: (set().union(*(models[i][n][0] for i in stages[l])), all(models[i][n][1] for i in stages[l])) for n in names}
                   for l in labels]
    verdict = []
    if deciding:
        verdict, more = decide(arms, deciding)
        warnings += more
        big = sorted({n for n in {name.split("/")[0] for name in deciding} & set(names) for _, _, c in files if len(c[n]["runs"]) > min(LOOKS)})
        if big:
            warnings.append(f"WARNING more than {min(LOOKS)} runs of {', '.join(big)} in one launch: runs launched together may pass or fail "
                            "together, and luck then makes a gap more often than the p-value says")
        named = {f"{row['case']}/{check}" for rows in summaries for row in rows or [] for check in row.get("deciding", [])}
        if named != deciding and any(summaries):
            warnings.append(f"WARNING `run` was given {', '.join(sorted(named)) or 'no deciding check'}, not {', '.join(sorted(deciding))}: "
                            "checks chosen after seeing the results make the p-value too low, and their number sets the threshold")
    for warning in warnings:
        print(f"ab-test-instructions compare: {warning}", file=sys.stderr)

    added = [f"{l} = {' + '.join(paths[i] for i in stages[l])}" for l in labels if len(stages[l]) > 1]
    lines = ["Cell = passes/runs.", *(x for a in added for x in ("", a)), *(l for w in warnings for l in ("", w)), *verdict, "",
             *grader_table(arms, labels, names), "", *arm_table(arms, arms_rows, arms_models)]
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"ab-test-instructions compare: wrote {out}")
    if verdict:
        print("\n".join(verdict[1:]))


# grade: the judge alone, on stored replies. `claude plugin eval` has no such mode, so
# a one-case arm copies the replies in its workspace, each read by its own copy of the
# check, and its agent only answers "ok". Same judge as a real run, called on a file: a
# verdict may still differ from the one a real run would get.

GRADE_FLAGS = ("--pass", "--fail", "--replies", "--judge-model", "--runs", "--max-cost-usd")


def read_check(path):
    """The text of a check read by the judge; refuses any other type of grader."""
    with open(path, encoding="utf-8-sig") as f:
        text = f.read()
    head = frontmatter(text)
    kind = re.search(r"""^type[ \t]*:[ \t]*["']?(\w+)""", head, re.M)
    if not kind or kind[1] != "llm":
        die("grade", f"{path} is not read by the judge: its frontmatter needs `type: llm`")
    other = [k for k in re.findall(r"^([\w-]+)[ \t]*:", head, re.M) if k not in ("type", "name", "weight")]
    if other:
        print(f"ab-test-instructions grade: WARNING {', '.join(other)} of {path} not used: "
              "the judge reads the stored reply and the text of the check only", file=sys.stderr)
    body = re.sub(r"\A---[ \t]*\n.*?^---[ \t]*$", "", text, count=1, flags=re.S | re.M).strip()
    if not body:
        die("grade", f"{path} has no text for the judge")
    return body


def stored_replies(opts):
    """[(path, verdict it deserves or None)], from the three folder flags."""
    found = []
    for flag, expected in (("--pass", "PASS"), ("--fail", "FAIL"), ("--replies", None)):
        for d in opts.get(flag, []):
            if not os.path.isdir(d):
                die("grade", f"{flag} {d}: not a directory")
            names = sorted(n for n in os.listdir(d) if not n.startswith("."))
            odd = [n for n in names if not n.endswith((".md", ".txt")) or not os.path.isfile(os.path.join(d, n))]
            if odd:
                die("grade", f"{flag} {d}: only .md and .txt files, one per reply; found {', '.join(odd[:5])}")
            if not names:
                die("grade", f"{flag} {d}: no reply in it")
            found += [(os.path.join(d, n), expected) for n in names]
    if not found:
        die("grade", "give the stored replies: --pass DIR, --fail DIR or --replies DIR")
    return found


def reply_name(i):
    return f"reply-{i + 1:03}"


def grade_arm(arm, items):
    """The one-case arm, from [(text of a check, path of the reply it judges)]. Neutral
    names: the judge may see them, and must not learn the verdict expected of a reply."""
    case = os.path.join(arm, "evals", "stored-replies")
    for d in (os.path.join(arm, ".claude-plugin"), os.path.join(case, "graders"), os.path.join(case, "replies")):
        os.makedirs(d)

    def put(path, text):
        with open(os.path.join(arm, path), "w", encoding="utf-8") as f:
            f.write(text)

    put(".claude-plugin/plugin.json", json.dumps({"name": os.path.basename(arm), "version": "0.0.0",
                                                  "description": "Stored replies to grade again"}))
    put(os.path.join(case, "case.yaml"), 'schema_version: "1.0"\nname: "stored-replies"\n'
                                         'context:\n  scaffold_script: "scaffold.sh"\n')
    put(os.path.join(case, "prompt.md"), "---\nmax_turns: 2\n---\n\n"
                                         "Reply with the single word ok. Do not open any file.\n")
    # A git repository of its own, or git finds the runner's.
    put(os.path.join(case, "scaffold.sh"), f"set -e\ngit init -q .\ncp -r {shlex.quote(os.path.join(case, 'replies'))} replies\n")
    for i, (check, path) in enumerate(items):
        name = reply_name(i)
        shutil.copyfile(path, os.path.join(case, "replies", f"{name}.md"))
        put(os.path.join(case, "graders", f"{name}.md"),
            f"---\ntype: llm\nfocus:\n  source: file\n  path: replies/{name}.md\n---\n\n{check}\n")


def launch_judge(cmd, tmp, items, judge, readings, cap):
    """(exit code, result or None) of a paid launch where `judge` reads the `items` of
    `grade_arm`, set up under `tmp`."""
    arm, raw = os.path.join(tmp, "stored-replies"), os.path.join(tmp, "result.json")
    grade_arm(arm, items)
    # --threshold 0: a FAIL is a verdict here, not an error of the command.
    rc = launch(cmd, ["claude", "plugin", "eval", arm, "--scaffold", "--model", "haiku",
                      "--judge-model", judge, "--runs", str(readings), "--ablation", "none", "--threshold", "0",
                      *(["--max-cost-usd", cap] if cap else []),
                      "--trust-plugin", "--no-publish", "--json", raw],
                output=sys.stderr, kept="keeping only the verdicts claude has written")
    return rc, read_result(raw)


def run_errors(res):
    return sorted({str(r["error"]) for c in res["cases"] for r in c["arms"].get("with", []) if r.get("error")})


def read_verdicts(res, checks, readings):
    """(one row per verdict, [(reply, reading) without one])."""
    rows, missing = [], []
    runs = [r for c in res["cases"] for r in c["arms"].get("with", [])]
    for i in range(readings):
        graders = {g["name"]: g for g in (runs[i].get("graders") or [])} if i < len(runs) else {}
        for name, (path, expected) in checks.items():
            votes = judge_votes(graders.get(name, {}))
            if not votes:
                missing.append((path, i))
                continue
            rows.append({"reply": path, "expected": expected, "reading": i,
                         "verdict": "PASS" if graders[name]["passed"] else "FAIL",
                         "votes": ["PASS" if v else "FAIL" for v in votes]})
    return rows, missing


def print_verdicts(rows):
    def show(r):
        reading = f"  (reading {r['reading'] + 1})" if any(x["reading"] for x in rows) else ""
        print(f"  {r['verdict']}  {' '.join(r['votes'])}  {r['reply']}{reading}")

    for r in rows:
        show(r)
    known = [r for r in rows if r["expected"]]
    if not known:
        return
    wrong = [r for r in known if r["verdict"] != r["expected"]]
    fails = sum(r["verdict"] == "FAIL" for r in wrong)
    s = lambda n, word: f"{n} wrong {word}{'' if n == 1 else 'es' if word == 'PASS' else 's'}"
    print(f"ab-test-instructions grade: {len(wrong)} of {len(known)} verdicts wrong"
          + (f": {s(fails, 'FAIL')}, {s(len(wrong) - fails, 'PASS')}" if wrong else ""))
    for r in wrong:
        show(r)


def grade(args):
    if len(args) < 2 or any(a.startswith("-") for a in args[:2]):
        usage()
    grader, out, flags = args[0], args[1], args[2:]
    opts = parse_flags(flags)
    unknown = [f for f in opts if f not in GRADE_FLAGS]
    if unknown:
        die("grade", f"unknown flag {', '.join(unknown)}")
    if flags and not flags[0].startswith("-"):
        die("grade", f"{flags[0]} before the first flag: give each folder with --pass, --fail or --replies")
    for name in ("--pass", "--fail", "--replies"):
        if name in opts and not all(opts[name] or [""]):
            die("grade", f"{name} needs a folder")
    cap = opts.get("--max-cost-usd")
    if cap is not None and len(cap) != 1:
        die("grade", "--max-cost-usd takes one value")
    judge, runs = opts.get("--judge-model", ["haiku"]), opts.get("--runs", ["1"])
    if len(judge) != 1 or not judge[0]:
        die("grade", "--judge-model takes one value")
    if len(runs) != 1 or not re.fullmatch(r"[1-9][0-9]*", runs[0]):
        die("grade", "--runs N: a whole number above 0")
    if os.path.lexists(out):
        die("grade", f"{out} exists: give another name")
    check, replies, readings = read_check(grader), stored_replies(opts), int(runs[0])
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    move_tmpdir()
    print(f"ab-test-instructions grade: {len(replies)} replies x {readings} "
          f"reading{'s' if readings > 1 else ''}, judge {judge[0]}", flush=True)
    with tempfile.TemporaryDirectory(prefix="ab-test-grade-") as tmp:
        rc, res = launch_judge("grade", tmp, [(check, path) for path, _ in replies], judge[0], readings,
                               cap[0] if cap else None)
    if res is None:
        die("grade", f"no result from claude plugin eval (exit {rc}): see its output above")
    rows, missing = read_verdicts(res, {reply_name(i): r for i, r in enumerate(replies)}, readings)
    errors = run_errors(res)
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"judge": judge[0], "claude_version": res.get("claudeVersion"), "cost_usd": res.get("costUsd"),
                   "check": check, "run_errors": errors, "verdicts": rows}, f, ensure_ascii=False, indent=1)
    print_verdicts(rows)
    print(f"ab-test-instructions grade: ${res.get('costUsd') or 0:.3f} -> {out}")
    problems = [f"run error, do not trust these verdicts: {e}" for e in errors]
    problems += [f"no verdict for {p} (reading {i + 1})" for p, i in missing]
    if problems:
        sys.exit("\n".join(f"ab-test-instructions grade: {p}" for p in problems))
    if rc == 130:  # interrupted, though every verdict was written
        sys.exit(rc)


COMMANDS = {"edit": edit, "build": build, "diff": diff, "preflight": preflight,
            "run": run, "regrade": regrade, "compare": compare, "scan": scan, "grade": grade}


def main(argv):
    if "-h" in argv or "--help" in argv:
        print(__doc__.strip())
        sys.exit(0)
    if not argv or argv[0] not in COMMANDS:
        usage()
    COMMANDS[argv[0]](argv[1:])


if __name__ == "__main__":
    main(sys.argv[1:])
