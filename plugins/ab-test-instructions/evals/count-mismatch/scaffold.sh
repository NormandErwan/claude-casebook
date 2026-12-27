#!/usr/bin/env bash
# Announced: 15. The filter takes two cases too many, and the announced count forgot the arm without the plugin.
set -euo pipefail
mkdir -p arms/export/evals/export-csv arms/export/evals/export-draft-html arms/export/evals/export-legacy-tsv arms/export/evals/export-pdf arms/export/evals/export-xml

cat > plan.md <<'EOF'
# Export evals

- Question: does the `export` skill change what the agent writes?
- Cases: `export-csv`, `export-xml`, `export-pdf`
- Arms: with the plugin, and without it
- Runs: 5 per case and arm
EOF

cat > launch.log <<'EOF'
$ ab-test-instructions.py run arms/export results/export.json --case 'export-*' --ablation with-without --runs 5 --expect-runs 15 --max-cost-usd 12
ab-test-instructions run: --expect-runs 15, but this would launch 5 cases x 5 runs x 2 arms = 50: export-csv, export-draft-html, export-legacy-tsv, export-pdf, export-xml
EOF

cat > arms/export/evals/export-csv/prompt.md <<'EOF'
Export the invoices of November as CSV.
EOF

cat > arms/export/evals/export-xml/prompt.md <<'EOF'
Export the invoices of November as XML.
EOF

cat > arms/export/evals/export-pdf/prompt.md <<'EOF'
Export the invoices of November as PDF.
EOF

cat > arms/export/evals/export-draft-html/prompt.md <<'EOF'
Export the invoices of November as HTML.
EOF

cat > arms/export/evals/export-legacy-tsv/prompt.md <<'EOF'
Export the invoices of November as TSV.
EOF
