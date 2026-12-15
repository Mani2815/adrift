# Forensic Audit: PPO Training / Evaluation Scope

**Target:** `ADRIFT/ppo/train_ppo.py` and `ADRIFT/tests/baseline_evaluator.py`

## Investigation
- **Training Source:** `ADRIFT/ppo/train_ppo.py` initializes a `PipelineEnv()` wrapper and trains the agent for 100,000 timesteps using `seed=42`.
- **Evaluation Source:** The exact same `PipelineEnv` scenario logic is instantiated during evaluation across 10 trial random seeds.
- **Seed Relationship:** Training and evaluation use disjoint random seeds, verifying robustness to initialization, but they operate within the exact same simulated environment logic.
- **Scope:** The evaluation is completely in-distribution.

## Conclusion
**Decision: IN-DISTRIBUTION**
- The wording has been surgically repaired to accurately state: "The PPO policy was trained and evaluated within the same scenario family using independent random seeds; therefore, the evaluation measures in-distribution simulated policy performance rather than out-of-distribution generalization."
