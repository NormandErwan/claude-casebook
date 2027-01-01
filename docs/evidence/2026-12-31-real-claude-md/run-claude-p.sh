#!/usr/bin/env bash
# One run of a case with `claude -p` and a real CLAUDE.md, set up like a run of `claude plugin eval`.
# usage: run-claude-p.sh CLAUDE_MD CASE_DIR OUT_DIR [extra claude options]
# Leaves OUT_DIR/files (the working folder), trace.jsonl and loaded.jsonl (the rule files loaded).
# CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC is set as on the bench: without it, Claude Code's own instructions differ (the series of
# 2026-12-31 ran without it, and without the commit of CLAUDE.md below).
# Exit 0: valid run. Anything else: the run does not count.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
rules=$(realpath "$1"); case_dir=$(realpath "$2"); out=$(realpath -m "$3"); shift 3

# Claude Code does not load a CLAUDE.md that sits in a session's scratchpad.
case "$out/" in */scratchpad/*|*/.artifact-work/*) echo "refused: CLAUDE.md is not loaded under $out" >&2; exit 2;; esac
[ ! -e "$out" ] || { echo "refused: $out exists" >&2; exit 2; }
parent=$(dirname "$out")
while :; do
  for f in CLAUDE.md .claude/CLAUDE.md CLAUDE.local.md AGENTS.md; do
    [ ! -e "$parent/$f" ] || { echo "refused: $parent/$f would load too" >&2; exit 2; }
  done
  [ "$parent" != / ] || break
  parent=$(dirname "$parent")
done

mkdir -p "$out/files" "$out/config" "$out/tmp"
(cd "$out/files" && bash "$case_dir/scaffold.sh")
cp "$rules" "$out/files/CLAUDE.md"
# In a real project, CLAUDE.md is committed: left untracked, it would show in the git status that the agent receives.
if [ -d "$out/files/.git" ]; then git -C "$out/files" add CLAUDE.md && git -C "$out/files" commit -q --amend --no-edit; fi
prompt=$(awk 'seen == 2 { print } /^---$/ { seen++ }' "$case_dir/prompt.md")
# Claude Code calls this hook for each rule file it loads. It adds nothing to the conversation.
printf '{"hooks":{"InstructionsLoaded":[{"hooks":[{"type":"command","command":"tr -d \\"\\\\n\\" >> %s; echo >> %s"}]}]}}' \
  "$out/loaded.jsonl" "$out/loaded.jsonl" > "$out/hook.json"

cd "$out/files"
status=0
CLAUDE_CONFIG_DIR="$out/config" TMPDIR="$out/tmp" "$here/clean-env.sh" \
  env CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 timeout 600 \
  claude -p "$prompt" --model claude-haiku-5-5 --max-turns 30 --settings "$out/hook.json" \
  --tools Task,Edit,Glob,Grep,NotebookEdit,Read,Skill,TaskStop,ToolSearch,Write \
  --allowedTools Read,Glob,Grep,Edit,Write --permission-mode dontAsk --strict-mcp-config \
  --output-format stream-json --verbose "$@" \
  < /dev/null > "$out/trace.jsonl" 2> "$out/stderr.txt" || status=$?

loaded=$(jq -r .file_path "$out/loaded.jsonl" 2>/dev/null | sort -u || true)
if [ "$loaded" != "$out/files/CLAUDE.md" ]; then echo "INVALID: rule files loaded: ${loaded:-none}" >&2; exit 3; fi
exit "$status"
