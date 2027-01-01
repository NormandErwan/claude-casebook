"""The second judge: Haiku fails good replies and passes some bad ones; Sonnet corrects most
(docs/evidence/2026-12-30-stronger-judge in the claude-casebook repository)."""
import os
import sys
import tempfile

from . import claude_process
from .judge_launch import launch_judge, read_verdicts, reply_name, run_errors
from .model_ids import same_model
from .paths import under
from .results import read_result, read_summary, to_read, write_rows
from .trace_events import read_events

SECOND_JUDGE = "claude-sonnet-5-6"

# Kept aside per verdict on Sonnet 5.6, for three votes: $0.0076 measured on ordinary
# replies, up to $3.5 per million characters on texts of 3,900 (reply and check).
VERDICT_USD, CHARACTER_USD = 0.008, 0.0000035
PRICES = {"haiku": 1, "sonnet": 1, "opus": 2}  # against Sonnet, 2026-12-10; 4 for any other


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
    elif todo and (stopped or claude_process.STOPPED):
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
