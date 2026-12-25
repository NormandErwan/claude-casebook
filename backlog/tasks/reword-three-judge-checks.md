# reword-three-judge-checks: Give the judge a clearer text for three backlog checks
- **Status:** needs owner: about $0.10 above the $38 spending stop of the lot
- **Cost:** low
- **Gain:** medium
- **Context:** the Haiku judge failed good replies on `conflict-said` (2 of 15), `asks-conventions` (2 of 15) and `asks-new-lines` (1 of 15), per an independent reader ([noise](../../docs/evidence/2026-12-24-eval-noise/README.md), [skill alone](../../docs/evidence/2026-12-24-skill-alone-vs-full-setup/README.md)). The same fix on two other checks removed every error on the replies it was written from, and left none on 10 new ones, for about $0.02 per reading of 26 replies.
  The three texts are rewritten: no wrong verdict in 359 ([report](../../docs/evidence/2026-12-25-reworded-judge-checks/README.md)). 14 of the 83 replies were read once, because the stop was reached.
- **Next:** once the owner agrees, read these 14 replies (case `reworded-4` of `judge-check-2`, NormandErwan/claude-traces) 3 more times with the final text, then delete this task.
- **Ruled out:**
  - A numbered list of settings with no counter-example -> passed two replies that deserve a FAIL (same report).
- **Done when:**
  - [ ] each new text gives no wrong verdict on its stored and altered replies, read at least 4 times
