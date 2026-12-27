# run-casebook-evals: Run the casebook evals and decide its marketplace entry
- **Status:** ready
- **Blocked by:** casebook-spec
- **Source:** [choices approved by the owner](../../docs/research/2026-12-23-quota-window-plan.md#choices-approved-by-the-owner-2026-12-23) (models, one case per requirement)
- **Cost:** high
- **Gain:** medium
<<<<<<< HEAD
- **Context:** a plugin enters the marketplace only once its evals pass (`CLAUDE.md`). `plugins/casebook/evals/` has 2 cases, both for `log-rule-incident` (`correction-files-row`, `control-no-correction`), written and load-checked, never scored (`EVALS.md`). The evals of `ab-test-instructions` belong to the plan `publish-eval-bench`. `control-no-correction` is a control: it can pass without the plugin, so the evidence rests on `correction-files-row` alone. Owner, 2026-12-24: use the models of the `Source` and add the missing cases. The case files still name `claude-sonnet-5-5`; `--model` overrides it. Retrospective row 2026-11-03 "An eval case grades a file the agent must write while the case grants no tool that writes files" asks for a pilot first; `EVALS.md` now passes `--allow-tools Write Edit`.
- **Next:** from the requirements of `plugins/casebook/SPEC.md`, write the "Rule-to-case list" of `ab-test-instructions` for `log-rule-incident`, and show it to the owner. Then write the missing cases, follow the order of [`EVALS.md`](../../EVALS.md#before-a-scored-run) "Before a scored run", and pilot each with `ab-test-instructions.py preflight`: the no-plugin arm must not list the skill, and the correction case must be able to write `casebook/retrospective.md`.
=======
- **Context:** a plugin enters the marketplace only once its evals pass (`CLAUDE.md`). `plugins/casebook/evals/` has 2 cases, both for `log-rule-incident` (`correction-files-row`, `control-no-correction`), written and load-checked, never scored (`EVALS.md`). `control-no-correction` is a control: it can pass without the plugin, so the evidence rests on `correction-files-row` alone. Owner, 2026-12-24: use the models of the `Source` and add the missing cases. The case files still name `claude-sonnet-5-5`; `--model` overrides it. Retrospective row 2026-11-03 "An eval case grades a file the agent must write while the case grants no tool that writes files" asks for a pilot first; `EVALS.md` now passes `--allow-tools Write Edit`.
- **Next:** from the requirements of `plugins/casebook/SPEC.md`, write the "Rule-to-case list" of `ab-test-instructions` for `log-rule-incident`, and show it to the owner. Then write the missing cases, and pilot each with `ab-test-instructions.py preflight`: the no-plugin arm must not list the skill, and the correction case must be able to write `casebook/retrospective.md`.
>>>>>>> origin/main
- **Done when:**
  - [ ] Each requirement of `log-rule-incident` has a case that fails without the plugin, or is declared uncovered with the owner's reason
  - [ ] Cases explored on Sonnet 5.6, then the run that decides the release on Opus 5.6, with the number of runs of NormandErwan/Claude `docs/publication-threshold.md`; both recorded in a `casebook/provenance.md` row, with cost
  - [ ] The Write-grant retrospective row is decided
  - [ ] `casebook` listed in `.claude-plugin/marketplace.json` if the evals pass, or the reason it is not in the provenance row
- **Out of scope:** the hook-versus-no-hook comparison (next task).
