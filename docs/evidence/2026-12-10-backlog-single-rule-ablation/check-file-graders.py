# Score each regex grader that reads a file against the untouched scaffold of one case (free).
# Usage, from the repo root: python3 -I check-file-graders.py plugins/<name>/evals/<case>
import json, os, re, subprocess, sys, tempfile, glob
case_dir = sys.argv[1]
work = tempfile.mkdtemp()
subprocess.run(["bash", os.path.abspath(os.path.join(case_dir, "scaffold.sh"))], cwd=work, check=True, env={"PATH": os.environ["PATH"]})
def grade(g, root):
    fm = open(g).read().split("---")[1]
    d = {}
    for line in fm.strip().splitlines():
        k, v = line.split(":", 1); d[k.strip()] = json.loads(v.strip())
    if d.get("type") != "regex" or not isinstance(d.get("target"), dict): return None
    p = os.path.join(root, d["target"]["path"])
    text = open(p).read() if os.path.exists(p) else ""
    fl = 0
    for c in d.get("flags", ""): fl |= {"m": re.M, "i": re.I, "s": re.S}[c]
    n = len(re.findall(d["pattern"], text, fl)); m = d["match"]
    if m == "contains": return n > 0
    if m == "not_contains": return n == 0
    if m.startswith("count:"): return n == int(m[6:])
for g in sorted(glob.glob(os.path.join(case_dir, "graders", "*.md"))):
    r = grade(g, work)
    if r is not None: print(f"{os.path.basename(os.path.normpath(case_dir))}/{os.path.basename(g)}: untouched fixture -> {'PASS' if r else 'fail'}")
