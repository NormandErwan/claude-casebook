# check-arm-name-before-pilot: Refuse an arm whose plugin name differs from its folder, before the paid pilot
- **Status:** ready
- **Cost:** low
- **Gain:** low
- **Context:** `preflight` looks for the skills under the folder's name (`arm_name`), but Claude Code lists them under the `name` of `plugin.json`. A copy renamed only by its folder runs its paid pilot, then fails with "arm skills missing from roster" ($0.12 lost on 2026-12-26, `run-eval-bench-evals`). `build` writes both alike, so only an arm copied by hand is affected.
- **Next:** write the failing test: `preflight` refuses such an arm without launching the pilot.
- **Done when:**
  - [ ] `preflight` stops before the pilot, and its message gives both names
