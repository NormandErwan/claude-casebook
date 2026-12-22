# first-maintenance-pass: Run the first maintenance pass
- **Status:** blocked: due 2027-02-03, or earlier if a new model generation ships
- **Cost:** high
- **Gain:** high
- **Context:** `log-rule-incident` "Maintenance pass" (PR#10): on each new model generation and every three months, `/doctor prompt-audit` per plugin, then on the repository; each finding kept becomes a `retrospective.md` row. The last audits ran 2026-11-03 (PR #5), so the next pass is due by 2027-02-03, or earlier if a new model generation ships.
- **Next:** on the due date, run the audit on each plugin under `plugins/`, then on `.`.
- **Done when:**
  - [ ] every kept finding filed as a row in `casebook/retrospective.md`
  - [ ] this task's due date moved three months on, rather than the task deleted
