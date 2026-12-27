# measure-false-alarms: Measure how often the bench shows a gap between two identical texts
- **Status:** ready
- **Cost:** low
- **Gain:** medium
- **Context:** the bench is tested on removed rules, so on gaps that exist. No test was designed to count the gaps it shows when nothing differs, a limit named in the [study](../../docs/README.md). Two stored results give a first idea: one version of `backlog` run twice on the same trigger cases fired 18 and 19 times of 30 ([calibration](../../docs/evidence/2026-11-16--ab-harness-calibration/README.md)), and six cases ran 5 times, then 5 more, on one setup ([noise](../../docs/evidence/2026-12-24-eval-noise/README.md)).
- **Next:** split the 60 runs of the noise series into their two halves and compare them as two arms, from its `verdicts.jsonl`, at no cost.
- **Done when:**
  - [ ] a report gives the gaps found between the two halves, for the judge and for the reader
  - [ ] the owner has decided, on that report, whether a paid series on two identical arms is worth its cost
  - [ ] the study's limit on false alarms says what was found
