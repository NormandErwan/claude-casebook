# measure-false-alarms: Measure how often the bench shows a gap between two identical texts
- **Status:** needs owner: is a paid series on two identical arms worth its cost? The report recommends no, for now
- **Cost:** low
- **Gain:** medium
- **Context:** the bench is tested on removed rules, so on gaps that exist. How often it shows one when nothing differs was unknown. Two stored results were used: one version of `backlog` run twice on the same trigger cases fired 18 and 19 times of 30 ([calibration](../../docs/evidence/2026-11-16--ab-harness-calibration/README.md)), and six cases ran 5 times, then 5 more, on one setup ([noise](../../docs/evidence/2026-12-24-eval-noise/README.md)).
- **Next:** ask the owner to decide on the [report](../../docs/evidence/2026-12-27-false-alarms/README.md): about 90 runs ($10) for small gaps, 430 ($47) for clear ones. No paid series -> delete this task, tick it in its plan and drop its line from the study's "Future work".
- **Done when:**
  - [x] a report gives the gaps found between the two halves, for the judge and for the reader
  - [ ] the owner has decided, on that report, whether a paid series on two identical arms is worth its cost
  - [x] the study's limit on false alarms says what was found
