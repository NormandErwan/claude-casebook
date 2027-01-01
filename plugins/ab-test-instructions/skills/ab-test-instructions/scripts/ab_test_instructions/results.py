"""The two files of a run: the result of `claude plugin eval`, OUT.json, and its summary, OUT.runs.jsonl."""
import json
import os
import re


def read_result(path):
    """Result JSON of a launch, None when missing or cut short."""
    try:
        with open(path) as f:
            res = json.load(f)
    except (FileNotFoundError, ValueError):
        return None
    return res if isinstance(res, dict) and isinstance(res.get("cases"), list) else None


def summary_path(src):
    return re.sub(r"\.json$", "", src) + ".runs.jsonl"


def read_summary(path):
    """The rows `run` wrote beside a result, None without them."""
    if not os.path.exists(summary_path(path)):
        return None
    with open(summary_path(path)) as f:
        return [json.loads(line) for line in f if line.strip()]


def write_rows(out, rows):
    """Replace the summary of the result `out`."""
    path = summary_path(out)
    with open(path + ".new", "w", errors="backslashreplace") as f:
        f.writelines(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)
    os.replace(path + ".new", path)


def judge_votes(grader):
    """The votes of a check read by the judge, True for a PASS; [] for a script check.
    A trimmed result keeps them only as text, "judge votes: PASS FAIL PASS"."""
    text = re.match(r"judge votes: (.*)", grader.get("explanation") or "")
    return grader.get("judgeVotes") or [v == "PASS" for v in (text[1].split() if text else [])]


def to_read(row):
    """What the second judge must read in a row of the summary: each FAIL of the judge,
    and each PASS on a deciding check."""
    return row["judge_fails"] + row.get("judge_passes", [])
