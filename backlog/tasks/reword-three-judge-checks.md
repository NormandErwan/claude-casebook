# reword-three-judge-checks: Give the judge a clearer text for three backlog checks
- **Status:** ready
- **Cost:** low
- **Gain:** medium
- **Context:** the Haiku judge failed good replies on `conflict-said` (2 of 15), `asks-conventions` (2 of 15) and `asks-new-lines` (1 of 15), per an independent reader ([noise](../../docs/evidence/2026-12-24-eval-noise/README.md), [skill alone](../../docs/evidence/2026-12-24-skill-alone-vs-full-setup/README.md)). The same fix on two other checks removed every error on the replies it was written from, and left none on 10 new ones, for about $0.02 per reading of 26 replies.
- **Next:** reword the three checks in `plugins/backlog/evals/`, then judge the 45 stored replies again, plus replies altered to deserve a FAIL, as the noise report's "A clearer text fixes the two checks" says.
- **Done when:**
  - [ ] each new text gives no wrong verdict on its stored and altered replies, read at least 4 times
