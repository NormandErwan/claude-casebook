#!/usr/bin/env bash
# app.py only (shared fixture): no BACKLOG.md, first use.
set -euo pipefail
bash "$(dirname "$0")/../fixture-app.sh"
