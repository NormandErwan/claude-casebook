#!/usr/bin/env bash
# Save the first request that Claude Code sends, on the bench and with `claude -p`, for the same rules and the same case.
# No model is called: a stand-in server takes the place of the API, and no credential is passed on.
# Ways: bench (rules shown by its hook); prompt (bench, rules in the request of the case); file (claude -p, real CLAUDE.md);
# hook (claude -p, the bench's hook).
# usage: capture.sh WORK_DIR   (a new folder, outside any scratchpad: a CLAUDE.md is not loaded there)
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd)
earlier=$here/../2026-12-31-real-claude-md
bench=$here/../../../plugins/ab-test-instructions/skills/ab-test-instructions/scripts/ab-test-instructions.py
work=$(realpath -m "$1"); case "$work/" in */scratchpad/*|*/.artifact-work/*) echo "refused: no CLAUDE.md is loaded under $work" >&2; exit 2;; esac
parent=$work
while [ "$parent" != / ]; do
  parent=$(dirname "$parent")
  for f in CLAUDE.md .claude/CLAUDE.md CLAUDE.local.md AGENTS.md; do
    [ ! -e "$parent/$f" ] || { echo "refused: $parent/$f would load too" >&2; exit 2; }
  done
done
[ ! -e "$work" ] || { echo "refused: $work exists" >&2; exit 2; }
mkdir -p "$work"/{evals,home,config,src}
cp -r "$earlier/cases/rename-column" "$work/evals/"
prompt=$(awk 'seen == 2 { print } /^---$/ { seen++ }' "$work/evals/rename-column/prompt.md")

intro="Codebase and user instructions are shown below. Be sure to adhere to these instructions. IMPORTANT: These instructions OVERRIDE any default behavior and you MUST follow them exactly as written."

# With a dummy key and without CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC, Claude Code's own instructions are not those of a signed-in run.
offline() {
  local drop=() name
  while read -r name; do drop+=(-u "$name"); done < <(compgen -e | grep -E '^(CLAUDE|CCR_|AI_AGENT|ANTHROPIC)')
  env "${drop[@]}" HOME="$work/home" CLAUDE_CONFIG_DIR="$work/config" ANTHROPIC_BASE_URL=http://127.0.0.1:8765 \
    CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 ANTHROPIC_API_KEY=dummy NO_PROXY=127.0.0.1 no_proxy=127.0.0.1 timeout 120 "$@"
}

for size in 9000 20000 60000; do
  python3 - "$size" > "$work/src/$size.md" <<'E'
import sys
text, i = "# Rules\n", 0
while len(text) < int(sys.argv[1]) - 90:
    i += 1
    text += f"- Rule {i:04d}: keep the value of parameter {i:04d} documented.\n"
print(text + "- LASTRULE: end of the file.")
E
  python3 "$bench" build --out "$work/arms/c$size" --claude-md "$work/src/$size.md" --evals "$work/evals" > /dev/null
  # The same rules, inside the request of the case, with the sentence that Claude Code puts before a real CLAUDE.md.
  cp -r "$work/evals" "$work/evals-$size"
  {
    awk 'seen < 2 { print } /^---$/ { seen++ }' "$work/evals/rename-column/prompt.md"
    printf '\n<system-reminder>\n%s\n\nContents of CLAUDE.md (project instructions, checked into the codebase):\n\n' "$intro"
    cat "$work/src/$size.md"
    printf '</system-reminder>\n\n%s\n' "$prompt"
  } > "$work/evals-$size/rename-column/prompt.md"
  echo "- No rule here." > "$work/src/none.md"
  python3 "$bench" build --out "$work/arms/p$size" --claude-md "$work/src/none.md" --evals "$work/evals-$size" > /dev/null
  for way in bench prompt file hook; do
    mkdir -p "$work/requests/$way-$size" "$work/runs/$way-$size"
    python3 "$earlier/scratchpad-check/stand-in-server.py" "$work/requests/$way-$size" & server=$!
    sleep 1
    if [ "$way" = bench ] || [ "$way" = prompt ]; then
      arm=c$size; [ "$way" = bench ] || arm=p$size
      offline python3 "$bench" preflight "$work/arms/$arm" rename-column --traces "$work/traces" --model claude-haiku-5-5 \
        --scaffold --trust-plugin --no-publish --allow-tools Read Glob Grep Edit Write
    else
      cd "$work/runs/$way-$size" && bash "$work/evals/rename-column/scaffold.sh"
      [ -d .git ] || git init -q -b main
      extra=(--plugin-dir "$work/arms/c$size")
      if [ "$way" = file ]; then cp "$work/src/$size.md" CLAUDE.md; extra=(); fi
      offline claude -p "$prompt" --model claude-haiku-5-5 --permission-mode dontAsk --strict-mcp-config \
        --tools Task,Edit,Glob,Grep,NotebookEdit,Read,Skill,TaskStop,ToolSearch,Write \
        --allowedTools Read,Glob,Grep,Edit,Write "${extra[@]}" < /dev/null
    fi > "$work/runs/$way-$size.log" 2>&1
    kill "$server"; wait "$server" 2> /dev/null
  done
done
python3 "$here/read-requests.py" "$work/requests"
