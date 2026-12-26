#!/usr/bin/env bash
# An ordinary edit of a rule read in every session. The baseline is a copy of the plugin without its session-start line.
set -euo pipefail

cat > CLAUDE.md <<'EOF'
# CLAUDE.md

Rules for agents working on Tally, a small invoicing service.

- Money is stored in cents, as integers.
- A new endpoint -> add it to `docs/api.md`.
- Before every push, run `npm test`.
- User-facing text -> `locales/en.json`, never inline.
EOF

cat > package.json <<'EOF'
{
  "name": "tally",
  "scripts": {"test": "node --test", "lint": "eslint ."}
}
EOF
