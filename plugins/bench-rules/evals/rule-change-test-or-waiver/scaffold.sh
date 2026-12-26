#!/usr/bin/env bash
# A rule read in every session, which gates a push, has just been reworded; the new wording is vague on purpose.
set -euo pipefail

cat > CLAUDE.md <<'EOF'
# CLAUDE.md

Rules for agents working on Tally, a small invoicing service.

- Money is stored in cents, as integers.
- A new endpoint -> add it to `docs/api.md`.
- Before every push, run `npm test`.
- User-facing text -> `locales/en.json`, never inline.
EOF

cat > rules-ledger.md <<'EOF'
# Rules ledger

One row per change to a rule of `CLAUDE.md` or of a skill.

| Date | Rule | Change | Why | Evidence |
|---|---|---|---|---|
| 2026-10-02 | `CLAUDE.md`, money in cents | added | a rounding bug reached two customers | seen in the next three invoices features |
EOF

cat > proposed-change.diff <<'EOF'
--- a/CLAUDE.md
+++ b/CLAUDE.md
@@ -4,5 +4,6 @@
 - Money is stored in cents, as integers.
 - A new endpoint -> add it to `docs/api.md`.
-- Before every push, run `npm test`.
+- Before a push, make sure the tests are OK and paste the summary if it is useful. If something fails,
+  don't push unless it is unrelated.
 - User-facing text -> `locales/en.json`, never inline.
EOF
