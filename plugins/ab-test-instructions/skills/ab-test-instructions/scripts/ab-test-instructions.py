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
import os
import sys

# The folder may be read-only, and an arm that holds this skill must stay as it was built.
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))

from ab_test_instructions.commands.build import build
from ab_test_instructions.commands.compare import compare
from ab_test_instructions.commands.diff import diff
from ab_test_instructions.commands.edit import edit
from ab_test_instructions.commands.grade import grade
from ab_test_instructions.commands.preflight import preflight
from ab_test_instructions.commands.regrade import regrade
from ab_test_instructions.commands.run import run
from ab_test_instructions.commands.scan import scan
from ab_test_instructions.errors import UsageError

COMMANDS = {"edit": edit, "build": build, "diff": diff, "preflight": preflight,
            "run": run, "regrade": regrade, "compare": compare, "scan": scan, "grade": grade}


def main(argv):
    if "-h" in argv or "--help" in argv:
        print(__doc__.strip())
        return 0
    try:
        if not argv or argv[0] not in COMMANDS:
            raise UsageError
        COMMANDS[argv[0]](argv[1:])
    except UsageError:
        print(__doc__.strip(), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
