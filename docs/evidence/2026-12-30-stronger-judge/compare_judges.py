#!/usr/bin/env python3
"""Compare two judges on stored replies: the method of README.md, beside this file, ready to run again.

  compare_judges.py collect WORK --traces DIR [--known FILE...] [--max-per-check N]
      Free. Takes from DIR (a clone of claude-traces) each reply that a judge has read, on checks that no
      FILE (a verdicts.jsonl) holds. Prints how many new checks there are and what the two judges would cost.
      Writes what the reader reads, without votes or names of runs, and the prompt to give them.
  compare_judges.py collect WORK --traces DIR --again FILE
      Free. Takes the replies of FILE again, with the reader's verdicts it holds: for a new judge model.
  compare_judges.py grade WORK --max-cost-usd X [--haiku MODEL] [--sonnet MODEL]
      PAID. Both judges read each reply. Run it again to go on where it stopped: X covers all of WORK.
  compare_judges.py analyse WORK [--with FILE...]
      Free. Writes WORK/verdicts.jsonl, then prints the errors and the tests: these replies alone, then with FILE.

WORK is a new folder outside the repository. Tests: test_compare_judges.py.
"""
import argparse
import collections
import json
import os
import random
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GRADE = os.path.join(HERE, "../../../plugins/ab-test-instructions/skills/ab-test-instructions/scripts/ab-test-instructions.py")
PROMPT = os.path.join(HERE, "../2026-12-24-eval-noise/reader-prompt.md")
JUDGES = {"haiku": "claude-haiku-5-5", "sonnet": "claude-sonnet-5-6"}
PRICE = {"haiku": .0005, "sonnet": .0076}  # per verdict, measured on 2026-12-30
MARGIN = .35  # no launch with less than this left: grade stops between two readings, not inside one
LABELS = {"haiku": "Haiku", "sonnet": "Sonnet", "both": "Haiku, its FAILs graded again by Sonnet"}


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def load(work):
    with open(os.path.join(work, "rows.json"), encoding="utf-8") as f:
        return json.load(f)


def text_judged(run, focus):
    """What the judge read: the last message of the run, or the file its check names."""
    if isinstance(focus, dict) and focus.get("source") == "file":
        path = os.path.join(run, "files", focus["path"])
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as f:
                return f.read()
    if focus != "last_message" or not os.path.isfile(os.path.join(run, "trace.jsonl")):
        return None
    text = None
    with open(os.path.join(run, "trace.jsonl"), encoding="utf-8") as f:
        for line in f:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if event.get("type") == "result":
                text = event.get("result")
    return text


def judged(traces):
    """(row, reply found) for each verdict of a judge. `judge-check*` grades stored replies again: left out."""
    for folder, dirs, files in os.walk(traces):
        dirs[:] = sorted(d for d in dirs if d not in (".git", "files") and not d.startswith("judge-check"))
        for name in ("pilot.json", "result.json"):
            if name not in files:
                continue
            with open(os.path.join(folder, name), encoding="utf-8") as f:
                cases = json.load(f).get("cases", [])
            for case in cases:
                config = {g["name"]: g.get("config") or {} for g in case["graders"]}
                for arm, runs in case["arms"].items():
                    for i, result in enumerate(runs):
                        run = os.path.join(folder, case["name"], f"{arm}-{i}")
                        for g in result.get("graders") or []:
                            if not g.get("judgeVotes"):
                                continue
                            text = text_judged(run, config[g["name"]].get("focus"))
                            same = bool(text) and text.strip()[:300] == (g.get("evidence") or "").strip()[:300]
                            yield {"series": os.path.relpath(folder, traces).split(os.sep)[0], "case": case["name"], "check": g["name"],
                                   "run": os.path.relpath(run, traces).replace(os.sep, "/"), "criteria": config[g["name"]].get("criteria"),
                                   "reply": text, "reader": None, "certainty": None}, same


def pack(work, rows, rng):
    """One file per text of a check, its replies in random order under ids that say nothing."""
    groups = collections.defaultdict(list)
    for r in rows:
        if not r["reader"]:
            groups[r["criteria"]].append(r)
    texts = sorted(groups)
    rng.shuffle(texts)
    for n, criteria in enumerate(texts, 1):
        rng.shuffle(groups[criteria])
        parts = [f"CRITERION {n}\n\n{criteria}\n"]
        for m, r in enumerate(groups[criteria], 1):
            r["id"] = f"C{n}-{m:02}"
            parts.append(f"TEXT {r['id']} START\n{r['reply']}\nTEXT {r['id']} END\n")
        write(os.path.join(work, "judge-pack", f"criterion-{n}.md"), "\n".join(parts))
    if texts:
        write(os.path.join(work, "reader-prompt.md"), reader_prompt(work, len(texts), sum(map(len, groups.values()))))
    return len(texts), sum(map(len, groups.values()))


def reader_prompt(work, files, total):
    """The prompt of the first reader, with this pack's folder and numbers."""
    with open(PROMPT, encoding="utf-8") as f:
        text = re.search(r"~~~~~~text\n(.*?)~~~~~~", f.read(), re.S)[1]
    for old, new in (("the ten files <dir>/judge-pack/criterion-1.md to criterion-10.md", f"the files <dir>/judge-pack/criterion-1.md to criterion-{files}.md"),
                     ("followed by 10 texts", "followed by its texts"), ("100 verdicts in all", f"{total} verdicts in all"),
                     ("only those ten files", "only those files"), ("opus-verdicts.jsonl", "reader-verdicts.jsonl"),
                     ("per line, 100 lines", f"per line, {total} lines"), ("has 100 valid lines", f"has {total} valid lines"),
                     ("of the 100 lines", f"of the {total} lines"), ("<dir>", os.path.abspath(work))):
        if old not in text:
            sys.exit(f"collect: {PROMPT} no longer holds {old!r}: adapt reader_prompt()")
        text = text.replace(old, new)
    return text


def collect(a):
    if os.path.exists(a.work):
        sys.exit(f"collect: {a.work} exists: give a new folder")
    again = {(r["run"], r["check"]): r for r in read_lines(a.again)} if a.again else None
    known = {(r["case"], r["check"]) for path in a.known for r in read_lines(path)}
    rows, lost = [], []
    for row, same in judged(a.traces):
        key = row["run"], row["check"]
        if key not in again if again is not None else (row["case"], row["check"]) in known:
            continue
        if not same:
            lost.append(row)
            continue
        if again is not None:
            row.update({k: again[key].get(k) for k in ("series", "reader", "certainty", "reason") if k in again[key]})
        rows.append(row)
    if again is not None and len(rows) != len(again):
        sys.exit(f"collect: {len(rows)} replies found of the {len(again)} of {a.again}")
    rng = random.Random(0)
    if a.max_per_check:
        by_check = collections.defaultdict(list)
        for r in rows:
            by_check[r["case"], r["check"]].append(r)
        rows = [r for group in by_check.values() for r in rng.sample(group, min(len(group), a.max_per_check))]
    checks = collections.Counter((r["case"], r["check"]) for r in rows)
    print(f"{len(checks)} {'' if again is not None else 'new '}check{'s' if len(checks) != 1 else ''}, {len(rows)} replies")
    for (case, check), n in sorted(checks.items()):
        print(f"  {case} / {check}: {n}")
    if lost:
        print(f"left out: {len(lost)}, the text the judge read is not in the traces")
        for r in lost:
            print(f"  {r['run']} / {r['check']}")
    if not rows:
        return
    files, to_read = pack(a.work, rows, rng)
    write(os.path.join(a.work, "rows.json"), json.dumps(rows, ensure_ascii=False))
    print(f"to read by the reader: {to_read} replies in {files} files" + (f", prompt in {a.work}/reader-prompt.md" if to_read else ""))
    print(f"the two judges: about ${len(rows) * sum(PRICE.values()):.2f}, {2 * len(launches(rows))} launches")


def launches(rows):
    """The replies to grade together: same case, same check, same text of the check."""
    groups = {}
    for i, r in enumerate(rows):
        groups.setdefault((r["case"], r["check"], r["criteria"]), []).append(i)
    return list(groups.items())


def verdict_file(work, n, judge):
    return os.path.join(work, "out", f"{n:03}-{judge}.json")


def spent(work):
    """What every launch cost, kept in a log: a result file deleted by hand still counts."""
    path = os.path.join(work, "spent.jsonl")
    return sum(r["cost_usd"] for r in read_lines(path)) if os.path.exists(path) else 0


def grade(a):
    rows, models = load(a.work), {"haiku": a.haiku, "sonnet": a.sonnet}
    for n, ((case, check, criteria), ids) in enumerate(launches(rows)):
        folder = os.path.join(a.work, "in", f"{n:03}")
        write(os.path.join(folder, "check.md"), f"---\ntype: llm\n---\n\n{criteria}\n")
        for i in ids:
            write(os.path.join(folder, "replies", f"{i:04}.md"), rows[i]["reply"])
        for judge, model in models.items():
            out = verdict_file(a.work, n, judge)
            if os.path.exists(out):
                verdicts(out, model, ids)
                continue
            left = a.max_cost_usd - spent(a.work)
            if left < MARGIN:
                sys.exit(f"grade: ceiling reached, ${spent(a.work):.2f} spent of ${a.max_cost_usd:.2f}")
            os.makedirs(os.path.dirname(out), exist_ok=True)
            done = subprocess.run([sys.executable, GRADE, "grade", os.path.join(folder, "check.md"), out, "--replies", os.path.join(folder, "replies"),
                                   "--judge-model", model, "--max-cost-usd", f"{left:.2f}"], capture_output=True, text=True)
            if not os.path.exists(out):
                sys.exit(f"grade: no result for {case} / {check}, cost unknown: check it before going on\n{done.stderr[-600:]}")
            with open(out, encoding="utf-8") as f, open(os.path.join(a.work, "spent.jsonl"), "a", encoding="utf-8") as log:
                log.write(json.dumps({"file": os.path.basename(out), "cost_usd": json.load(f)["cost_usd"] or 0}) + "\n")
            verdicts(out, model, ids)
            print(f"{case} / {check}, {judge}: {len(ids)} verdicts, ${spent(a.work):.2f} spent in all", flush=True)


def verdicts(path, model, ids):
    """{index of the reply: its votes, as in PPF}. Stops on a result that is not whole."""
    with open(path, encoding="utf-8") as f:
        res = json.load(f)
    if res["judge"] != model:
        sys.exit(f"{path} comes from {res['judge']}, not {model}: use a new folder")
    votes = {int(os.path.basename(v["reply"])[:-3]): "".join(x[0] for x in v["votes"]) for v in res["verdicts"] if v["verdict"]}
    if res.get("run_errors") or set(votes) != set(ids):
        sys.exit(f"{path}: {len(set(ids) - set(votes))} replies without a verdict, errors {res.get('run_errors')}. Delete the file, then run grade again")
    return votes


def analyse(a):
    rows, path = load(a.work), os.path.join(a.work, "reader-verdicts.jsonl")
    read = {v["id"]: v for v in read_lines(path)} if os.path.exists(path) else {}
    missing = [r["id"] for r in rows if not r["reader"] and read.get(r["id"], {}).get("verdict") not in ("PASS", "FAIL")]
    if missing:
        sys.exit(f"analyse: {len(missing)} replies without a verdict of the reader in {path}, like {missing[0]}")
    for n, (_, ids) in enumerate(launches(rows)):
        for judge in JUDGES:
            out = verdict_file(a.work, n, judge)
            if not os.path.exists(out):
                sys.exit(f"analyse: {out} is missing: run grade again")
            with open(out, encoding="utf-8") as f:
                model = json.load(f)["judge"]
            for i, votes in verdicts(out, model, ids).items():
                rows[i][judge] = votes
    kept = []
    for r in rows:
        new = not r["reader"]
        if new:
            v = read[r["id"]]
            r.update(reader=v["verdict"], certainty=v["certainty"], reason=v.get("reason", ""))
        kept.append({**{k: r[k] for k in ("series", "case", "check", "run", "reader", "certainty")}, "read_for_this_test": new,
                     "haiku": r["haiku"], "sonnet": r["sonnet"], **({"reason": r["reason"]} if r.get("reason") else {})})
    write(os.path.join(a.work, "verdicts.jsonl"), "".join(json.dumps(r) + "\n" for r in kept))
    report("These replies", kept)
    report("These replies, without the borderline ones", [r for r in kept if r["certainty"] != "borderline"])
    if a.earlier:
        report("With the earlier replies", kept + [r for path in a.earlier for r in read_lines(path)])
    print(f"Spent: ${spent(a.work):.2f}\n\nReplies on which the judges disagree, for the owner to settle a sample:")
    for r in kept:
        if verdict(r, "haiku") != verdict(r, "sonnet"):
            print(f"  {r['run']} / {r['check']}: Haiku {r['haiku']}, Sonnet {r['sonnet']}, reader {r['reader']} ({r['certainty']})")


def verdict(row, judge):
    if judge == "both":
        judge = "sonnet" if verdict(row, "haiku") == "FAIL" else "haiku"
    votes = row[judge]
    return "PASS" if votes.count("P") * 2 > len(votes) else "FAIL"


def wrong(rows, judge):
    """(wrong FAILs, wrong PASSes) against the reader."""
    bad = [verdict(r, judge) for r in rows if verdict(r, judge) != r["reader"]]
    return bad.count("FAIL"), bad.count("PASS")


def permutation(gaps):
    """Exact two-sided p: how often is the total gap as large when the two judges are swapped, check by check?"""
    totals = {0: 1}
    for gap in gaps:
        after = collections.Counter()
        for total, ways in totals.items():
            after[total + gap] += ways
            after[total - gap] += ways
        totals = after
    return sum(w for total, w in totals.items() if abs(total) >= abs(sum(gaps))) / 2 ** len(gaps)


def compare(rows, first, second):
    gaps = collections.Counter()
    for r in rows:
        gaps[r["case"], r["check"]] += (verdict(r, first) != r["reader"]) - (verdict(r, second) != r["reader"])
    return {"p": permutation(list(gaps.values())), "ahead": sum(g > 0 for g in gaps.values()),
            "behind": sum(g < 0 for g in gaps.values()), "checks": len(gaps)}


def report(title, rows):
    print(f"## {title}: {len(rows)} verdicts, {sum(r['reader'] == 'FAIL' for r in rows)} deserve a FAIL\n")
    print("| Judge | Wrong FAILs | Wrong PASSes | Total wrong |\n|---|---|---|---|")
    for judge, label in LABELS.items():
        fails, passes = wrong(rows, judge)
        print(f"| {label} | {fails} | {passes} | {fails + passes} |")
    print()
    for first, second in (("haiku", "sonnet"), ("haiku", "both"), ("both", "sonnet")):
        t = compare(rows, first, second)
        print(f"- {LABELS[second]}, against {LABELS[first]}: fewer errors on {t['ahead']} checks, more on {t['behind']}, of {t['checks']}; p = {t['p']:.3f}")
    print()


def main(argv):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(required=True)
    q = sub.add_parser("collect")
    q.add_argument("work")
    q.add_argument("--traces", required=True)
    q.add_argument("--known", nargs="+", default=[])
    q.add_argument("--again")
    q.add_argument("--max-per-check", type=int)
    q.set_defaults(do=collect)
    q = sub.add_parser("grade")
    q.add_argument("work")
    q.add_argument("--max-cost-usd", type=float, required=True)
    for judge, model in JUDGES.items():
        q.add_argument(f"--{judge}", default=model)
    q.set_defaults(do=grade)
    q = sub.add_parser("analyse")
    q.add_argument("work")
    q.add_argument("--with", dest="earlier", nargs="+", default=[])
    q.set_defaults(do=analyse)
    a = p.parse_args(argv)
    a.do(a)


if __name__ == "__main__":
    main(sys.argv[1:])
