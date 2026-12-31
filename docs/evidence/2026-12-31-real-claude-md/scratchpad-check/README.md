# Is a `CLAUDE.md` in a scratchpad sent to the model?

**No, on Claude Code 2.1.332 and 2.1.358 (2026-12-31).** The first check cost nothing: [`stand-in-server.py`](stand-in-server.py) took the place of the model's API, saved each request, and answered with an error.
Claude Code tries again after an error, hence several requests per run.

Each run was `claude -p "Bonjour"` in a folder whose `.claude/CLAUDE.md` held one made-up rule. The options and the variables were those of the
[runner of 2026-11-27](https://github.com/NormandErwan/Claude/blob/main/docs/evidence/dated-notes/run.sh), with Sonnet 5.5.

| Version | Folder | Requests with the rule | "not loading" lines in the log |
|---|---|---|---|
| 2.1.332 | `/tmp/claude-0/<project>/<session id>/scratchpad/dn/runs/N4-r1/w` | 0 of 6 | 26 |
| 2.1.358 | `/tmp/claude-0/<project>/<session id>/scratchpad/dn/runs/N4-r2/w` | 0 of 4 | 26 |
| 2.1.332 | `/root/probe-dn-<random>/runs/N4-r3/w` | 6 of 6 | 0 |
| 2.1.358 | `/root/probe-dn-<random>/runs/N4-r4/w` | 4 of 4 | 0 |

The line of the log, written only with `--debug-file`:

> [CLAUDE.md] not loading (path): it, or what it links to, is in a session's scratchpad, a folder laid out like one (claude/&lt;project&gt;/&lt;session id&gt;/scratchpad or claude/s/&lt;12 digits&gt;/scratchpad), or a folder named .artifact-work. To load it, move it out of that folder.

## Asking the model

The owner proposed a second check, on the real model: ask `claude -p` to list, word for word, the project instructions it received, or to answer "AUCUNE" (none). Haiku 5.5, no tool, so it could not open the file.
Claude Code 2.1.358, 2026-12-31, $0.007 for the six runs.

| Folder | Answer |
|---|---|
| Inside a scratchpad | "AUCUNE", 3 of 3 |
| Elsewhere | the 39 rules, 3 of 3 |

**To check it again:** start `python3 stand-in-server.py <empty folder>`, set `ANTHROPIC_BASE_URL=http://127.0.0.1:8765` and a dummy `ANTHROPIC_API_KEY`, run `claude -p`, then search the saved requests for the rule.
