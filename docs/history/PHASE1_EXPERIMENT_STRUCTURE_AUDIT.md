# Phase 1G — PPO Seed / Experiment Structure Verification

## Executive Summary

**Conclusion: The manuscript claims are largely accurate but with one critical nuance: the "10 evaluation seeds" are actually 10 trials with different random seeds per scenario, not 10 distinct environment seeds in the RL sense. The PPO training seed is confirmed as 42.**

---

## 1. Source Files Inspected

| File | Purpose |
|------|---------|
| `ppo/ppo_configuration.json` | PPO hyperparameters including seed |
| `ppo/train_ppo.py` | Training script |
| `evaluation/experiment_runner.py` | Evaluation loop with seeds |
| `evaluation/results/results.csv` | Experimental results |

---

## 2. PPO Training Seed

**From `ppo/ppo_configuration.json`:**
```json
{
    "seed": 42
}
```

**From `ppo/train_ppo.py`:**
```python
ppo_config = {
    ...
    "seed": 42
}
model = PPO("MlpPolicy", env, verbose=1, **ppo_config)
```

✅ **CONFIRMED**: PPO training seed = 42, single training run.

---

## 3. Evaluation Structure

### 3.1 From `experiment_runner.py`:

```python
for system in systems:                    # 2 systems
    settings.PPO_ENABLED = (system == "PPO Agent")
    for scenario in scenarios:            # 7 scenarios
        for trial in range(10):           # 10 trials
            random.seed(trial)            # Seed = 0,1,2,...,9
            np.random.seed(trial)
            # ... run 250 events ...
```

### 3.2 Verified from `results.csv`:
- **140 total trials** (7 scenarios × 2 systems × 10 trials)
- **10 trials per scenario per system** ✅
- **250 events per trial** (hardcoded in loop) ✅
- **2 engines** (Baseline Rule Engine, PPO Agent) ✅
- **7 scenarios** ✅

### 3.3 Paired Observations:
- Each scenario has 10 Baseline trials and 10 PPO trials
- Same seeds (0-9) used for both systems per scenario
- **70 paired observations** per system comparison (7 scenarios × 10 seeds) ✅

---

## 4. Critical Nuance: "Evaluation Seeds" vs "Random Seeds"

**Manuscript says:** "evaluated across 10 environment/evaluation seeds"

**Implementation reality:**
- The seeds (0-9) are set via `random.seed(trial)` and `np.random.seed(trial)` **before each trial**
- These control:
  - `FaultSimulator` randomness (Gaussian noise on values)
  - `RecoveryExecutor` success probabilities
  - Any other `random`/`numpy` usage in the trial
- They are **NOT** Gymnasium environment seeds (the env doesn't use `reset(seed=...)`)
- They are **NOT** separate environment instances with different dynamics

**This is a terminology issue**: The manuscript calls them "environment/evaluation seeds" but they are simply **trial-level random seeds** for stochastic components.

---

## 5. Discrepancy Check

| Manuscript Claim | Code Reality | Match? |
|------------------|--------------|--------|
| PPO training seed = 42 | ✅ `seed: 42` in config | ✅ YES |
| One PPO training run | ✅ Single `model.learn(100000)` | ✅ YES |
| 10 evaluation seeds | ⚠️ 10 trial random seeds (0-9) | 🟡 TERMINOLOGY |
| 7 scenarios | ✅ 7 scenarios in list | ✅ YES |
| 250 events/trial | ✅ `for _ in range(250)` | ✅ YES |
| 2 engines | ✅ 2 systems in loop | ✅ YES |
| 140 engine-level trials | ✅ 140 rows in results.csv | ✅ YES |
| 70 paired observations | ✅ 7 scenarios × 10 seeds | ✅ YES |

---

## 6. Additional Findings

### 6.1 PPO Training Details
- **Timesteps**: 100,000 (from `train_ppo.py`)
- **Environment**: `PipelineEnv` (custom, simulates scenarios)
- **Eval during training**: `LearningCurveLogger` callback every 5,000 steps, 5 episodes each
- **Checkpoints**: Every 10,000 steps
- **Model saved**: `models/ppo_agent.zip`

### 6.2 Evaluation Uses Trained Model
- `experiment_runner.py` sets `settings.PPO_ENABLED = True`
- `RecoveryEngine` initializes `PPOInferenceEngine()` which loads `models/ppo_agent.zip`
- No retraining during evaluation

### 6.3 Seed 42 Used in Training Env
```python
# train_ppo.py
env = PipelineEnv()
eval_env = PipelineEnv()
model = PPO("MlpPolicy", env, verbose=1, **ppo_config)  # seed=42
```
The `PipelineEnv.reset(seed=seed)` is called by SB3 internally with the model's seed.

---

## 7. Classification

| Issue | Classification |
|-------|----------------|
| PPO training seed = 42 | ✅ VERIFIED / NO ACTION |
| Single training run | ✅ VERIFIED / NO ACTION |
| 10 evaluation "seeds" | 🟡 CLARIFICATION ONLY (terminology: trial random seeds) |
| 7 scenarios, 250 events | ✅ VERIFIED / NO ACTION |
| 140 trials, 70 paired | ✅ VERIFIED / NO ACTION |
| No multi-seed PPO training | 🟠 ANALYSIS REQUIRED (manuscript says "training-seed robustness not assessed") |

---

## 8. Required Manuscript Clarification

**Current text:** "the PPO policy was trained once with seed 42 and subsequently evaluated across 10 environment/evaluation seeds"

**Proposed correction:** "the PPO policy was trained once with seed 42 and subsequently evaluated across 10 trials per scenario with different random seeds (0–9) controlling stochastic components (fault simulation noise, recovery success probabilities). This assesses evaluation variability rather than training-seed robustness."
