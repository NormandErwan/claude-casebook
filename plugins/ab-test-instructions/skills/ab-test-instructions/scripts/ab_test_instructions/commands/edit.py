"""edit: arm text derived by one checked edit, never by regex."""
from ..errors import UsageError, die


def edit(args):
    if len(args) != 3:
        raise UsageError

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
