# receipt-claude-version: Tie a pilot's receipt to the Claude Code version
- **Status:** ready
- **Cost:** low
- **Gain:** low
- **Context:** `test-rule-change.py run` accepts a pilot made with the same files, model and tools, whatever the Claude Code version. The version moved from 2.1.357 to 2.1.358 between two series of 2026-12-24 ([report](../../docs/evidence/2026-12-24-audit-case-on-opus/README.md), Method). An update can change what a session loads, so an old pilot may vouch for a setup that no longer exists.
- **Next:** write the failing test: `run` warns when the pilot's receipt names another version than `claude --version`.
- **Done when:**
  - [ ] the receipt holds the version, and `run` warns on another one, without refusing
  - [ ] a receipt with no version still works
