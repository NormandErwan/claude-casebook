# observe-backlog-30-days: Check 30 days of use after the release that closes the last open incident
- **Status:** blocked: until 2027-01-31, day 30
- **Cost:** low
- **Gain:** high
- **Context:** spec `plugins/backlog/SPEC.md` success criterion (owner, 2026-12-19): 30 days of daily use with no known incident filed again; a requirement with no incident is `met` at the end of it, with the stated limit (a situation that never arose is untested). Requirements: all. Release: `backlog` 0.6.0, rolled out on 2027-01-01 to NormandErwan/Claude, NormandErwan/Intelligence and this repository (owner); day 30 is 2027-01-31.
- **Next:** on 2027-01-31, grep the ledgers on the spec's `Ledgers checked` line for `backlog` rows dated after the release.
- **Done when:**
  - [ ] each row found is mapped to a requirement in the spec, or none found
  - [ ] the spec's statuses updated: `met` where no incident recurred, a new task where one did
- **Out of scope:** Haiku (out of scope for V1).
