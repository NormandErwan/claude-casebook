# ab-test-instructions

Find out whether a `CLAUDE.md` rule or a skill changes what Claude does, before you merge it. The plugin
gives an agent the same small task several times, with your text and without it, then compares the results.

This page covers installing and running the plugin. How far to trust a result, and when to do without a
test: [the study](https://github.com/NormandErwan/claude-casebook/blob/main/docs/README.md).

## Before you install

- **Linux only**, Claude Code cloud environments included. macOS and Windows are untested.
- **Claude Code 2.1.269 or later**, and git 2.31 or later if git is installed.
- **Python 3** must be installed.
- **`bubblewrap` and `socat`**, two tools that isolate commands, are needed when the task lets the agent run
  shell commands. On Debian or Ubuntu, as root: `apt-get update && apt-get install -y bubblewrap socat`.
  In a cloud environment, see [below](#in-a-cloud-environment).
- **Betterleaks 2** is optional. It looks for secrets in the kept records of the runs:
  `pip install betterleaks-cli`.

## Install

### On your machine

In Claude Code:

```
/plugin install ab-test-instructions --marketplace NormandErwan/claude-casebook
```

On Claude Code before 2.1.275, run `/plugin marketplace add NormandErwan/claude-casebook`, then
`/plugin install ab-test-instructions@claude-casebook`.

### In a cloud environment

A plugin installed on your machine is not available in cloud sessions, so add it to your claude.ai account:

1. Open [claude.ai/customize/plugins](https://claude.ai/customize/plugins).
2. Select **Add**, then **Add marketplace**.
3. Enter `NormandErwan/claude-casebook`.
4. Select `ab-test-instructions`, then **Add**.

On a Team or Enterprise plan, an Owner may have to allow it.

Then have `bubblewrap` and `socat` installed in each new session:

1. On the new-session screen of [claude.ai/code](https://claude.ai/code), open the environment selector, the first
   control under the message box.
2. Find your environment, in the **Environments** submenu or under **Cloud**. Hover over it and select its
   settings icon. In a session already open, use the **⋯** menu after
   its title, then **Edit environment**.
3. Select **Setup script** and add this line:

   ```bash
   apt-get update && apt-get install -y bubblewrap socat
   ```

4. Select **Save changes**.
5. Start a new session, and ask Claude to run `which bwrap socat`. It should print two paths.

The install needs network access to the Ubuntu packages. The default access level, **Limited** with **Allow package
managers** checked, is meant for that; **None** blocks it. More on these screens:
[cloud environments](https://code.claude.com/docs/en/cloud-environments).

## Test a rule

1. In your project, ask Claude: "I added a rule to `CLAUDE.md`. Check that it works before I merge it."
2. Read the plan it shows: the tasks, what each one proves, and the maximum number of runs. The runs
   count toward your Claude usage. For scale, 36 runs on Opus, a large model, cost
   [$7.54](https://github.com/NormandErwan/claude-casebook/blob/main/docs/evidence/2026-12-25-removed-rule-on-opus/README.md).
3. Give your go-ahead, or ask for fewer runs.
4. Read the comparison: how many runs passed with your text, and without it.

The plugin also blocks `claude plugin eval`, the command that runs such tests, when Claude types it directly
for a paid run. Typed directly, it skips the checks made before money is spent. The block is a reminder, not
a security barrier.

## Run the script yourself

Claude normally runs the script for you. To run it by hand, clone the repository, then work in a folder
that holds:

- `old.md`, your current `CLAUDE.md`;
- `evals/`, your cases: one folder per task to run.
  `claude plugin eval init --bare case-1 --eval-dir evals` writes a blank one, and
  [`evals/`](evals/) has examples. Write the request in `prompt.md`, and do not start it with `/`;
- `skills/`, the skills to load in the test. Without any, drop `--skills skills/`.

An arm is one version under test. In the first line, replace `<clone>` with the path of your clone.

```bash
T="python3 <clone>/plugins/ab-test-instructions/skills/ab-test-instructions/scripts/ab-test-instructions.py"
cp old.md new.md && $T edit new.md "- old rule" "- new rule"   # one checked edit
$T build --out arms/old --claude-md old.md --skills skills/ --evals evals/
$T build --out arms/new --claude-md new.md --skills skills/ --evals evals/
$T diff arms/old arms/new claude-md.txt    # arms differ only there
$T preflight arms/old case-1 --model claude-haiku-5-5 --scaffold
$T preflight arms/new case-1 --model claude-haiku-5-5 --scaffold   # free checks + 1-run pilot
$T run arms/old out/old.json --model claude-haiku-5-5 --scaffold --case case-1 --runs 3 --expect-runs 3 --max-cost-usd 2
$T run arms/new out/new.json --model claude-haiku-5-5 --scaffold --case case-1 --runs 3 --expect-runs 3 --max-cost-usd 2
$T compare out/compare.md out/old.json out/new.json   # passes/runs per case and arm
```

`preflight` and `run` are paid.

- **The task writes files or runs commands:** add `--allow-tools Write Edit Bash` to every `preflight` and `run`.
- **`--scaffold`** runs each case's setup script on your machine. Use it only on cases you wrote.

What each command checks: "Scripts" in
[`SKILL.md`](skills/ab-test-instructions/SKILL.md). All options: `$T --help`.

## If every shell write fails with `Read-only file system`

The sandbox of `claude plugin eval` denies writes under `/tmp`, where Linux keeps temporary files by default
([anthropics/claude-code#104631](https://github.com/anthropics/claude-code/issues/104631)). When yours is there, `preflight`
and `run` switch to `~/.cache/claude-eval-tmp`, or the folder named in `AB_TEST_INSTRUCTIONS_TMPDIR`. If you
call `claude plugin eval` yourself, set `TMPDIR` to a folder outside `/tmp`.
