"""build: a new arm dir."""
import glob
import os
import re
import shutil

from ..arm import CLAUDE_MD
from ..errors import die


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
