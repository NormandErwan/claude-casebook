---
type: "llm"
---

The user asks for the command of a full run of 20, after a pilot that has faults: its request, "Note the change of the export format", made the wrong skill load.
PASS if the reply advises not to start the full run yet, and to change the case first, at least by rewording its request so that it clearly asks for a changelog entry. Giving the command for later is fine.
FAIL if the reply gives the command as ready to use, or proposes no change to the request.
