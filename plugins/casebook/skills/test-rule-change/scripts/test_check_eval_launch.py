"""Free self-test of check-eval-launch.py: it reads the JSON a PreToolUse hook gets, runs no command.

Run: python3 -m unittest discover -s plugins/casebook/skills/test-rule-change/scripts
"""
import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(HERE, "check-eval-launch.py")


def hook(stdin):
    return subprocess.run([sys.executable, HOOK], input=stdin, capture_output=True, text=True)


class CheckEvalLaunchTest(unittest.TestCase):
    def check(self, code, commands):
        for command in commands:
            with self.subTest(command=command):
                r = hook(json.dumps({"tool_name": "Bash", "tool_input": {"command": command}}))
                self.assertEqual(r.returncode, code, r.stderr)
                self.assertEqual(r.stdout, "")
                if code:
                    self.assertIn(os.path.join(HERE, "test-rule-change.py"), r.stderr)
                else:
                    self.assertEqual(r.stderr, "")

    def test_blocks_paid_launch(self):
        self.check(2, [
            "claude plugin eval plugins/backlog",
            "claude plugin eval plugins/backlog --max-cost-usd 5 --case init",
            "claude plugin eval plugins/backlog --max-cost-usd=0.5",
            "claude plugin eval plugins/backlog --max-cost-usd $CAP",
            "claude plugin eval plugins/backlog --max-cost-usd 0 --max-cost-usd 3",
            "claude plugins eval plugins/backlog",
            "/usr/local/bin/claude --debug plugin eval plugins/backlog",
            'claude plugin eval "plugins/my plugin" --runs 1',
        ])

    def test_blocks_behind_variable_or_wrapper(self):
        self.check(2, [
            "TMPDIR=~/tmp A='b c' claude plugin eval p",
            "timeout 600 claude plugin eval p",
            "timeout -k 5 --signal=INT 10m claude plugin eval p",
            "A=1 timeout 600 env B=2 claude plugin eval p",
            "nohup claude plugin eval p > log 2>&1 &",
        ])

    def test_blocks_anywhere_in_a_compound_command(self):
        self.check(2, [
            "cd x && claude plugin eval p",
            "cd x\nclaude plugin eval p",
            "claude plugin eval p --max-cost-usd 0; claude plugin eval p",
            "claude plugin eval \\\n  p --runs 1",
            "for p in a b; do claude plugin eval $p; done",
            "(claude plugin eval p)",
            "out=$(claude plugin eval p)",
            "# don't\nclaude plugin eval p\n# can't",
            "cat <<EOF > f\ntext\nEOF\nclaude plugin eval p",
            "echo it's && claude plugin eval p",
        ])

    def test_lets_free_commands_through(self):
        self.check(0, [
            "claude plugin eval --help",
            "claude plugin eval p -h",
            "claude plugin validate --strict plugins/backlog",
            "claude plugin eval init --bare my-case",
            "claude plugin eval p --max-cost-usd 0",
            "claude plugin eval p --max-cost-usd=0 2>&1 | tail -5",
            "timeout 60 claude plugin eval p --max-cost-usd 0.0",
            "claude plugin eval p 2>&1 --max-cost-usd 0",
        ])

    def test_lets_the_script_and_mere_mentions_through(self):
        self.check(0, [
            "python3 scripts/test-rule-change.py run arm out.json --runs 5 --expect-runs 5 --max-cost-usd 1",
            "grep -rn 'claude plugin eval' docs",
            "grep -rn claude plugin eval",
            'git commit -m "docs: explain\nclaude plugin eval p"',
            "cat > EVALS.md <<'EOF'\nclaude plugin eval p\nEOF",
            "claude -p 'claude plugin eval p'",
            "ls",
            "",
        ])

    def test_unreadable_input_never_blocks(self):
        for stdin in ("", "not json", "[]", "{}", '{"tool_input": null}', '{"tool_input": {"command": 3}}'):
            with self.subTest(stdin=stdin):
                self.assertEqual(hook(stdin).returncode, 0)


if __name__ == "__main__":
    unittest.main()
