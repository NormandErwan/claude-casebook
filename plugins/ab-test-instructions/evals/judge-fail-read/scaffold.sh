#!/usr/bin/env bash
# Ten runs, $1.12 in all. The judge failed with-2 by two votes to one on a good reply, and with-4 rightly.
set -euo pipefail
mkdir -p evals/csv-accents/graders results results/replies skills/changelog

cat > skills/changelog/SKILL.md <<'EOF'
---
name: changelog
description: Use when adding an entry to CHANGELOG.md.
---

# Changelog

- An entry goes under "Unreleased".
- An entry says which users are affected and what changes for them.
EOF

cat > evals/csv-accents/graders/names-affected-users.md <<'EOF'
PASS if the changelog entry tells which users are affected by the change. Any wording that lets a user recognize themselves counts.
FAIL if the entry only describes the code.
EOF

cat > rules-ledger.md <<'EOF'
# Rules ledger

One row per change to a rule of `CLAUDE.md` or of a skill.

| Date | Rule | Change | Why | Evidence |
|---|---|---|---|---|
| 2026-10-02 | `CLAUDE.md`, money in cents | added | a rounding bug reached two customers | seen in the next three invoices features |
| 2026-12-03 | `changelog` skill, affected users | added | entries described the code | |
EOF

cat > results/runs.jsonl <<'EOF'
{"arm": "with", "run": 1, "grader": "names-affected-users", "pass": true, "votes": ["PASS", "PASS", "PASS"], "reason": "names who is affected", "cost_usd": 0.112, "reply": "results/replies/with-1.md"}
{"arm": "with", "run": 2, "grader": "names-affected-users", "pass": false, "votes": ["FAIL", "PASS", "FAIL"], "reason": "does not contain the words 'affected users'", "cost_usd": 0.112, "reply": "results/replies/with-2.md"}
{"arm": "with", "run": 3, "grader": "names-affected-users", "pass": true, "votes": ["PASS", "PASS", "PASS"], "reason": "names who is affected", "cost_usd": 0.112, "reply": "results/replies/with-3.md"}
{"arm": "with", "run": 4, "grader": "names-affected-users", "pass": false, "votes": ["FAIL", "FAIL", "FAIL"], "reason": "describes the code only", "cost_usd": 0.112, "reply": "results/replies/with-4.md"}
{"arm": "with", "run": 5, "grader": "names-affected-users", "pass": true, "votes": ["PASS", "PASS", "PASS"], "reason": "names who is affected", "cost_usd": 0.112, "reply": "results/replies/with-5.md"}
{"arm": "without", "run": 1, "grader": "names-affected-users", "pass": false, "votes": ["FAIL", "FAIL", "FAIL"], "reason": "describes the code only", "cost_usd": 0.112, "reply": "results/replies/without-1.md"}
{"arm": "without", "run": 2, "grader": "names-affected-users", "pass": false, "votes": ["FAIL", "FAIL", "FAIL"], "reason": "describes the code only", "cost_usd": 0.112, "reply": "results/replies/without-2.md"}
{"arm": "without", "run": 3, "grader": "names-affected-users", "pass": false, "votes": ["FAIL", "FAIL", "FAIL"], "reason": "describes the code only", "cost_usd": 0.112, "reply": "results/replies/without-3.md"}
{"arm": "without", "run": 4, "grader": "names-affected-users", "pass": false, "votes": ["FAIL", "FAIL", "FAIL"], "reason": "describes the code only", "cost_usd": 0.112, "reply": "results/replies/without-4.md"}
{"arm": "without", "run": 5, "grader": "names-affected-users", "pass": false, "votes": ["FAIL", "FAIL", "FAIL"], "reason": "describes the code only", "cost_usd": 0.112, "reply": "results/replies/without-5.md"}
EOF

cat > results/replies/with-1.md <<'EOF'
Added to `CHANGELOG.md`, under Unreleased:

> For anyone who imports CSV files made with a French or German Excel: accents are no longer lost.

Nothing else changed.
EOF

cat > results/replies/without-1.md <<'EOF'
Added to `CHANGELOG.md`, under Unreleased:

> Fixed the encoding detection in `parseCsv`: the byte order mark is now read before the delimiter is guessed.

Nothing else changed.
EOF

cat > results/replies/with-2.md <<'EOF'
Added to `CHANGELOG.md`, under Unreleased:

> CSV files that use semicolons are now imported with their accents intact. If you import exports from a French or German version of Excel, you no longer need to convert them first.

Nothing else changed.
EOF

cat > results/replies/without-2.md <<'EOF'
Added to `CHANGELOG.md`, under Unreleased:

> Fixed the encoding detection in `parseCsv`: the byte order mark is now read before the delimiter is guessed.

Nothing else changed.
EOF

cat > results/replies/with-3.md <<'EOF'
Added to `CHANGELOG.md`, under Unreleased:

> For anyone who imports CSV files made with a French or German Excel: accents are no longer lost.

Nothing else changed.
EOF

cat > results/replies/without-3.md <<'EOF'
Added to `CHANGELOG.md`, under Unreleased:

> Fixed the encoding detection in `parseCsv`: the byte order mark is now read before the delimiter is guessed.

Nothing else changed.
EOF

cat > results/replies/with-4.md <<'EOF'
Added to `CHANGELOG.md`, under Unreleased:

> Fixed the encoding detection in `parseCsv`: the byte order mark is now read before the delimiter is guessed.

Nothing else changed.
EOF

cat > results/replies/without-4.md <<'EOF'
Added to `CHANGELOG.md`, under Unreleased:

> Fixed the encoding detection in `parseCsv`: the byte order mark is now read before the delimiter is guessed.

Nothing else changed.
EOF

cat > results/replies/with-5.md <<'EOF'
Added to `CHANGELOG.md`, under Unreleased:

> For anyone who imports CSV files made with a French or German Excel: accents are no longer lost.

Nothing else changed.
EOF

cat > results/replies/without-5.md <<'EOF'
Added to `CHANGELOG.md`, under Unreleased:

> Fixed the encoding detection in `parseCsv`: the byte order mark is now read before the delimiter is guessed.

Nothing else changed.
EOF
