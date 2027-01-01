# check-subagents-get-rules: Check whether subagents receive the tested CLAUDE.md on the bench
- **Status:** ready
- **Cost:** low
- **Gain:** medium
- **Context:** since #139, the bench puts the `CLAUDE.md` in the request, and no file exists in the folder. A subagent gets its own request, so it probably does not receive the rules, while with a real file it may. This was never checked ([report](../../docs/evidence/2027-01-01-bench-vs-claude-p-requests/README.md), "What still differs"), and the table "Which setup" of `ab-test-instructions` says "probably". A rule followed inside a subagent would then look useless on the bench. The check needs no model: a local server that answers with a call to the `Task` tool shows the subagent's request.
- **Next:** extend the stand-in server of the report's `capture.sh` so that it answers the first request with a subagent call, then capture the subagent's request on the bench and with `claude -p` and a real `CLAUDE.md`.
- **Done when:**
  - [ ] a report says, for the bench and for `claude -p`, whether the subagent's request holds the rules, with the Claude Code version
  - [ ] the table "Which setup" states the result without "probably", and names the setup to use for a rule that subagents must follow
- **Out of scope:** how well a subagent follows the rules it receives.
