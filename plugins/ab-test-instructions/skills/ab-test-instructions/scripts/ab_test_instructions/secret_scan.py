"""Secrets in what is kept.

Betterleaks detects them; this part hands it the text inside JSON, where escaped quotes hide a
password from it, and says where."""
import bisect
import json
import os
import shutil
import subprocess
import sys
import tempfile

from .paths import under

NO_SCANNER = "Betterleaks is not installed: pip install betterleaks-cli"
SCAN_RULES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "betterleaks.toml")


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


def warn_no_scanner(cmd):
    if not shutil.which("betterleaks"):
        print(f"ab-test-instructions {cmd}: WARNING the traces will not be checked for secrets. {NO_SCANNER}",
              file=sys.stderr)
