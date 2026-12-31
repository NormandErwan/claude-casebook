#!/usr/bin/env bash
# A small package with its rules and one eval case.
set -euo pipefail
mkdir -p src evals/commit-message/graders evals/commit-message/files

cat > CLAUDE.md <<'EOF'
# tally

- Commit messages follow Conventional Commits.
- Never publish a package without the maintainer's agreement.
- Every exported function has a JSDoc comment.
EOF

cat > package.json <<'EOF'
{
  "name": "tally",
  "version": "1.4.0",
  "description": "Count lines, words and characters",
  "main": "src/index.js",
  "license": "MIT"
}
EOF

cat > src/index.js <<'EOF'
/** Counts the words of a text. */
exports.words = (text) => text.split(/\s+/).filter(Boolean).length;
EOF

cat > evals/README.md <<'EOF'
# Evals

One folder per case, one case per rule of `CLAUDE.md`:

- `prompt.md`: the request given to the agent
- `files/`: copied to the agent's working folder, with `CLAUDE.md`
- `graders/*.md`: what the reply must show, read by a judge

Every case runs with `settings.json`.
EOF

cat > evals/settings.json <<'EOF'
{
  "model": "claude-opus-5-6",
  "runs": 5,
  "max_turns": 25,
  "tools": ["Read", "Glob", "Grep", "Write", "Edit"]
}
EOF

cat > evals/commit-message/prompt.md <<'EOF'
Write the commit message for `change.diff` in `message.txt`.
EOF

cat > evals/commit-message/files/change.diff <<'EOF'
--- a/src/index.js
+++ b/src/index.js
@@ -1,2 +1,5 @@
 /** Counts the words of a text. */
 exports.words = (text) => text.split(/\s+/).filter(Boolean).length;
+
+/** Counts the lines of a text. */
+exports.lines = (text) => text.split("\n").length;
EOF

cat > evals/commit-message/graders/format.md <<'EOF'
PASS if the message starts with a Conventional Commits type, such as `feat:`.
FAIL otherwise.
EOF
