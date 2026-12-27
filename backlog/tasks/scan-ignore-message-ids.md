# scan-ignore-message-ids: Stop taking message ids for secrets in kept traces
- **Status:** ready
- **Cost:** low
- **Gain:** low
- **Context:** `ab-test-instructions.py scan` reported a "Generic API Key" in a trace on 2026-12-26. It was a message id of the API (`msg_` and 24 characters) that held the letters "KEY" by chance. The id was replaced by hand so that `scan` would pass. A false alarm repeated teaches people to ignore the real one.
- **Next:** write the failing test: an id of that form, made up, with "KEY" in it, in a trace. Then add the narrowest exception to `betterleaks.toml`.
- **Done when:**
  - [ ] `scan` passes on that trace, and still reports a key placed on the same line
