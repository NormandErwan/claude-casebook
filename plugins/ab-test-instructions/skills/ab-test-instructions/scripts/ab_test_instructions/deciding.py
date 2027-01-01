"""The deciding checks, `--deciding CASE/CHECK`: read, looked up in the cases, noted in a summary."""
import glob
import os
import re

from .cases import find_cases, frontmatter
from .errors import die
from .results import judge_votes, read_result, read_summary, write_rows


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


def written_checks(arm, picked):
    """What the `picked` cases say of their checks: (the "CASE/FILE" of each file of a check,
    [(case, a text that may name a check, on one line)])."""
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
    return files, [(case, " ".join(text.replace("''", "'").split())) for case, text in written]


def check_deciding(arm, picked, deciding):
    """Refuse, before paying, a deciding check that the launched cases do not have. A check
    has the name of its file, or one written there or in case.yaml. YAML has many ways to write a
    name: any found after `name:` is accepted. `run` warns later of one without verdict."""
    if not deciding:
        return
    files, written = written_checks(arm, picked)

    def known(name):
        return name in files or any(
            name.startswith(case + "/") and re.search(
                r"""\bname["']?\s*:\s*(?:[>|][+-]?\s*)?["']?""" + re.escape(name[len(case) + 1:]) + r"(?![\w-])", text)
            for case, text in written)

    unknown = sorted(name for name in deciding if not known(name))
    if unknown:
        die("run", f"--deciding {', '.join(unknown)}: no such check in the cases of this launch. "
                   f"Check files: {', '.join(sorted(files)) or 'none'}")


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
