# scan-traces-secrets: Look for secrets in the content of kept traces
- **Status:** ready
- **Cost:** low
- **Gain:** medium
- **Context:** `bench-rules.py` leaves out files named like credentials, but checks neither file contents nor the trace; the skill asks the agent to do it before committing traces. No incident known. Owner, 2026-12-26: an automatic check rather than an eval case, in the plan and before `run-eval-bench-evals` (a pilot's receipt covers the scripts). The script is Python standard library only.
- **Next:** look for an existing scanner to reuse (`search-first`), then give the owner the options: call it when installed, or a few patterns in the script.
- **Done when:**
  - [ ] a planted fake secret in a trace, and one in a kept file, are reported with their path, without printing the secret
  - [ ] `SKILL.md` says what the check covers and what it misses
