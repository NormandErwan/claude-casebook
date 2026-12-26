# compare-show-models: Show each arm's model in the comparison
- **Status:** ready
- **Cost:** low
- **Gain:** medium
- **Context:** `bench-rules.py compare` does not look at the model, so a gap between two arms run on different models can be credited to the rule. Comparing the same rules on two models is a normal use: owner, 2026-12-26, show and warn, never refuse. Done before `run-eval-bench-evals`, because a pilot's receipt covers every file of the plugin, scripts included. The stored results hold a model, maybe only the one written in the case: check what they hold when `--model` replaces it, else read the trace.
- **Next:** write the failing test: `compare` on two results from different models prints both models and a warning.
- **Done when:**
  - [ ] the comparison names the model each arm really ran on, also when `--model` replaced the case's
  - [ ] models that differ -> a warning says the gap includes the effect of the model; the table is still written
- **Out of scope:** refusing a comparison.
