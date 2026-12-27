"""Free self-test of check-eval-launch.py: it reads the JSON a PreToolUse hook gets, runs no command.

Run: python3 -m unittest discover -s plugins/ab-test-instructions/skills/ab-test-instructions/scripts
"""
import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(HERE, "check-eval-launch.py")


def hook(stdin):
    return subprocess.run([sys.executable, HOOK], input=stdin, capture_output=True, text=True, timeout=10)


class CheckEvalLaunchTest(unittest.TestCase):
    def check(self, code, commands):
        for command in commands:
            with self.subTest(command=command):
                r = hook(json.dumps({"tool_name": "Bash", "tool_input": {"command": command}}))
                self.assertEqual(r.returncode, code, r.stderr)
                self.assertEqual(r.stdout, "")
                if code:
                    self.assertIn(os.path.join(HERE, "ab-test-instructions.py"), r.stderr)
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
            "env A=1 claude plugin eval p",
            "exec claude plugin eval p",
            "sudo claude plugin eval p",
            "time claude plugin eval p",
            "echo p | xargs claude plugin eval",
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
            "if claude plugin eval p; then :; fi",
            "if a; then :; elif claude plugin eval p; then :; fi",
            "{ claude plugin eval p; }",
            "true | claude plugin eval p",
            "out=`claude plugin eval p`",
            "claude plugin \\\n eval p",
            "echo $((1<<2))\nclaude plugin eval p",
            "cat <<<EOF\nclaude plugin eval p\nEOF",
        ])

    def test_a_comment_neither_frees_nor_hides_a_launch(self):
        self.check(2, [
            "claude plugin eval p # --max-cost-usd 0",
            "claude plugin eval p --json out.json # free: --max-cost-usd 0 first",
            "cd x # it's here\nclaude plugin eval p --max-cost-usd 5 # that's all",
        ])
        self.check(0, ["ls # see; claude plugin eval p"])

    def test_large_command_is_read_fast(self):
        command = "cat > a.cpp <<\\EOF\n" + "out << claude << eval;\n" * 20000 + "EOF\nclaude plugin eval p"
        self.check(2, [command])  # hook() times out after 10 s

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
            "claude plugin eval p &>log --max-cost-usd 0",
        ])

    def test_lets_the_script_and_mere_mentions_through(self):
        self.check(0, [
            "python3 scripts/ab-test-instructions.py run arm out.json --runs 5 --expect-runs 5 --max-cost-usd 1",
            "grep -rn 'claude plugin eval' docs",
            "grep -rn claude plugin eval",
            'git commit -m "docs: explain\nclaude plugin eval p"',
            "cat > EVALS.md <<'EOF'\nclaude plugin eval p\nEOF",
            "cat > a <<\\EOF\nclaude plugin eval p\nEOF",
            "cat > a <<'EOF'\n  EOF\nclaude plugin eval p\nEOF",
            "cat <<'A' > a; cat <<'B' > b\nclaude plugin eval p\nA\nclaude plugin eval p\nB",
            "claude -p 'claude plugin eval p'",
            "ls",
            "",
        ])

    def test_unreadable_input_never_blocks(self):
        for stdin in ("", "not json", "[]", "{}", '{"tool_input": null}', '{"tool_input": {"command": 3}}'):
            with self.subTest(stdin=stdin):
                self.assertEqual(hook(stdin).returncode, 0)

    def test_hook_entries_let_bash_through_without_the_script(self):
        """`python3 <missing file>` exits 2, the code that blocks."""
        root = os.path.abspath(os.path.join(HERE, *[".."] * 5))
        for path in ("plugins/ab-test-instructions/hooks/hooks.json", ".claude/settings.json"):
            with self.subTest(path=path):
                with open(os.path.join(root, path)) as f:
                    (entry,) = json.load(f)["hooks"]["PreToolUse"]
                run = lambda dirs: subprocess.run(
                    ["bash", "-c", entry["hooks"][0]["command"]], capture_output=True, text=True,
                    input='{"tool_input": {"command": "claude plugin eval p"}}', env=dict(os.environ, **dirs))
                self.assertEqual(run({"CLAUDE_PLUGIN_ROOT": os.path.join(root, "plugins/ab-test-instructions"),
                                      "CLAUDE_PROJECT_DIR": root}).returncode, 2)
                self.assertEqual(run({"CLAUDE_PLUGIN_ROOT": "/missing", "CLAUDE_PROJECT_DIR": "/missing"}).returncode, 0)


if __name__ == "__main__":
    unittest.main()
