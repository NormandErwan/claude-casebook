#!/usr/bin/env bash
# Run a command without the variables of the surrounding cloud session, which change how Claude Code
# behaves. Only those that sign in are kept. Both ways of the test start through it.
# usage: clean-env.sh COMMAND...
set -euo pipefail
drop=()
while read -r name; do
  case "$name" in
    CLAUDE_CODE_PROVIDER_MANAGED_BY_HOST|CLAUDE_SESSION_INGRESS_TOKEN_FILE|CLAUDE_CONFIG_DIR) ;;
    *) drop+=(-u "$name") ;;
  esac
done < <(compgen -e | grep -E '^(CLAUDE|CCR_|AI_AGENT)' || true)
exec env "${drop[@]}" "$@"
