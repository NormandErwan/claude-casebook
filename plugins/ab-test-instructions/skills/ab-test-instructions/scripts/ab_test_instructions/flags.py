"""Reading the flags of a command line."""
import re
import sys

from .errors import die


def has_flag(flags, name):
    """True for `--x val` and `--x=val`."""
    return any(f.split("=")[0] == name for f in flags)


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


def split_tools(values):
    return [t.strip() for v in values for t in v.split(",")]


def granted(flags):
    """Tool names given to --allow-tools."""
    return split_tools(parse_flags(flags).get("--allow-tools", []))


def grants_bash(flags):
    """Whether --allow-tools grants Bash: Claude Code also splits one value on spaces, as in "Read Bash"."""
    given = " ".join(parse_flags(flags).get("--allow-tools", []))
    return any(t.startswith("Bash(") or t == "Bash" for t in re.findall(r"[^\s,()]+(?:\([^)]*\)?)?", given))


def dollars(cmd, flags):
    """The value of --max-cost-usd."""
    given = parse_flags(flags).get("--max-cost-usd") or [""]
    if len(given) != 1 or not re.fullmatch(r"\d+(\.\d*)?|\.\d+", given[0]):
        die(cmd, f"--max-cost-usd {' '.join(given)!r}: a number of dollars")
    return float(given[0])
