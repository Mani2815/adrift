# ADRIFT Camera-Ready Revision — Phase 2: Independent PPO Training-Seed Robustness Report

**Author / Role:** Senior Reinforcement Learning Researcher & Research Software Engineer
**Date:** 2026-10-12
**Target Submission:** ICDDS 2026 Camera-Ready Revision
**Phase:** Phase 2 — Independent PPO Training-Seed Robustness
**Verdict:** **PASS** (All completion criteria met and empirically verified across five independent policies)

---

## 1. Executive Summary

Phase 2 evaluated whether ADRIFT's PPO recovery policy is robust to random variation during neural policy training, moving beyond the submitted paper's single-policy evaluation (seed 42, 100k timesteps). Five genuinely independent PPO policies (seeds 42, 43, 44, 45, and 46) were trained from scratch under identical hyperparameter configurations, observation encodings, and reward schedules. All five models were then benchmarked alongside the Baseline Rule Engine across a fixed matrix of 70 evaluation conditions (7 scenarios × 10 evaluation seeds = 420 total trials) using pre-generated, SHA-256 fingerprinted identical event streams.

### Key Empirical Findings:
1. **Policy Robustness Across Training Seeds:**
   - The five independently trained PPO policies achieved a macro-mean recovery success rate of **99.55%** (range: 98.90% to 100.00%, inter-policy standard deviation: $\sigma_{\text{policy}} = 0.47\%$).
   - Seeds 42 and 43 achieved **100.00%** recovery success.
   - Seed 44 achieved **99.48%**, Seed 45 achieved **99.38%**, and Seed 46 achieved **98.90%**.
   - Baseline Rule Engine achieved **99.33%** (± 3.16%) across the matching 70 evaluation conditions.
2. **Scenario Concentration & Ceiling Effects:**
   - In **6 out of the 7 fault scenarios** (Sudden Drift, Gradual Drift, Incremental Drift, Recurring Drift, Consumer Crash, Data Processing Failure), **all 5 PPO models and the Baseline Rule Engine achieved exactly 100.00% recovery success** on every single evaluation trial.
   - Performance differentiation is concentrated strictly in the **High Latency** scenario:
     - Baseline Rule Engine: **95.31%** (± 7.47%)
     - PPO Seed 42: **100.00%**
     - PPO Seed 43: **100.00%**
     - PPO Seed 44: **96.37%**
     - PPO Seed 45: **95.66%**
     - PPO Seed 46: **92.27%**
     - PPO Macro-Mean: **96.86%** (± 3.26%, inter-seed range: 92.27%–100.00%)
3. **Statistical Significance & Unit of Analysis:**
   - When evaluating individual seeds paired with Baseline ($n = 70$ pairs), 63 to 66 pairs exhibit **zero difference** (both achieve 100%). With only 4 to 7 non-zero pairs, no individual seed reaches statistical significance at $\alpha = 0.05$ (Seeds 42 and 43: $W = 0.0, p = 0.0656$; Seeds 44–46: $p > 0.20$).
   - In a hierarchical variance decomposition of PPO recovery performance, **93.3% of variance is within-policy trial variability** ($\sigma^2_{\text{trial}} = 3.03$), while only **6.7% is between-policy training seed variability** ($\sigma^2_{\text{policy}} = 0.22$).

---

## 2. Stage 1 Verification: Phase 1 Baseline & Metric Definitions

Before training new models, the Phase 1 implementation and outputs were subjected to a rigorous mathematical and structural audit.

### 2.1 Recovery Success Metric Trace
- **Formula:** Within each 250-event trial $i$:
  $$\text{success\_rate\_pct}_i = \begin{cases} \frac{N_{\text{success}, i}}{N_{\text{triggers}, i}} \times 100.0 & \text{if } N_{\text{triggers}, i} > 0 \\ 100.0 & \text{if } N_{\text{triggers}, i} = 0 \end{cases}$$
- **Aggregation:** The engine-level reported metric is the unweighted arithmetic mean of these per-trial proportions across the $M = 70$ trials:
  $$\overline{\text{Success Rate}} = \frac{1}{M} \sum_{i=1}^{M} \text{success\_rate\_pct}_i$$
- **Clarification:** The metric is an **average of per-trial proportions**, not a binary indicator of whether a trial had zero failures.

### 2.2 Statistical Pairing & Wilcoxon Signed-Rank Test Reconciliation
In Phase 1, the Wilcoxon signed-rank test reported $W = 0.0, p = 0.004671$ on 70 pairs.
- **Decomposition:**
  - Total pairs submitted: 70
  - Zero-difference pairs ($x_i - y_i = 0$): 60 (all pairs in the other 6 scenarios)
  - Non-zero difference pairs ($x_i - y_i \ne 0$): 10 (all 10 in High Latency, where Baseline < PPO)
  - Effective pairs ranked ($N_{\text{eff}}$): 10
  - Sum of positive ranks ($W$): 0.0
- **Scientific Reconciliation:**
  SciPy's `scipy.stats.wilcoxon` excludes zero differences (`zero_method='wilcox'`). The test statistic is calculated exclusively from the 10 High Latency trials where Baseline dropped below 100%. Under a two-sided signed-rank test on 10 positive ranks, $p = 0.004671$. Thus, the reported statistical advantage in Phase 1 was entirely localized to the High Latency scenario.

---

## 3. Stage 2: Independent PPO Training Manifest

Five independent training runs were executed with explicit RNG isolation (`random.seed(S)`, `np.random.seed(S)`, `torch.manual_seed(S)`, Gym environment `reset(seed=S)`, and SB3 `seed=S`). Each run executed for **100,000 timesteps** in `PipelineEnv` using identical hyperparameters:

| Parameter | Value | Description |
|---|---|---|
| Policy Architecture | `MlpPolicy` | Fully connected 2-layer MLP (64 units each) |
| Learning Rate | 0.0003 | Constant learning rate |
| Rollout Steps (`n_steps`) | 2048 | Steps per environment rollout |
| Batch Size | 64 | Minibatch size for SGD |
| Epochs per Update | 10 | PPO optimization epochs |
| Discount Factor ($\gamma$) | 0.99 | Return discount |
| GAE Lambda ($\lambda$) | 0.95 | Generalized Advantage Estimation |
| Clip Range | 0.2 | Surrogate clipping $\epsilon$ |
| Value Coef / Max Grad Norm | 0.5 / 0.5 | Loss scaling & gradient clipping |

### Training Run Manifest:

| Seed | Checkpoint Path | SHA-256 Checkpoint Digest | Duration | Speed (fps) | Status |
|---|---|---|---|---|---|
| **42** | `.../training_seed_42/ppo_agent.zip` | `ba8f2ca573d6a2bc2d55682705d9c7bb8eb8e622b72459c55b6cbe19e9185a73` | 22.7s | 4,399.3 | **COMPLETED** |
| **43** | `.../training_seed_43/ppo_agent.zip` | `1e93c47c097833f5d5e2195fbc256e2ebaa8c05342a536f9a0082c5f11181fbb` | 21.1s | 4,738.0 | **COMPLETED** |
| **44** | `.../training_seed_44/ppo_agent.zip` | `b3be1e8735825ed32128b97b09337583768228198f1f89aa165f1e564dff4ec3` | 21.2s | 4,727.9 | **COMPLETED** |
| **45** | `.../training_seed_45/ppo_agent.zip` | `8bfd118731d5397cc9e3562634351a9a83ebba3db3f899b82bebb52cff3b20d1` | 21.5s | 4,643.0 | **COMPLETED** |
| **46** | `.../training_seed_46/ppo_agent.zip` | `fb4a0924f927f82a9a7a9187aebc453c2b8109bfaf6374f4b140665d95fa11bc` | 21.3s | 4,701.2 | **COMPLETED** |

*Verification:* Checkpoint hashes are completely distinct, confirming that each seed converged to an independent policy parameterization without directory cross-overwriting.

---

## 4. Stage 3 & 4: Evaluation Matrix Results

The evaluation matrix evaluated 1 Baseline Rule Engine + 5 PPO models on 7 scenarios × 10 evaluation seeds = 70 evaluation conditions (total 420 trials). All trials in each evaluation condition received mathematically identical input events and verified SHA-256 stream digests.

### 4.1 Summary by Training Seed (Macro View across 70 Trials Each)

| Model / Entity | Training Seed | $N_{\text{trials}}$ | Success Rate Mean (%) | Success Rate Std (%) | Uptime Mean (%) | Mean Decision Latency |
|---|---|---|---|---|---|---|
| **Baseline Rule Engine** | N/A | 70 | 99.3302% | ± 3.1647% | 99.9882% | **1.25 µs** (± 0.42 µs) |
| **PPO Policy 42** | 42 | 70 | **100.0000%** | ± 0.0000% | 99.9865% | 220.15 µs (± 91.22 µs) |
| **PPO Policy 43** | 43 | 70 | **100.0000%** | ± 0.0000% | 99.9868% | 202.89 µs (± 48.25 µs) |
| **PPO Policy 44** | 44 | 70 | 99.4819% | ± 1.8823% | 99.9868% | 197.59 µs (± 40.70 µs) |
| **PPO Policy 45** | 45 | 70 | 99.3799% | ± 2.0407% | 99.9846% | 200.16 µs (± 45.31 µs) |
| **PPO Policy 46** | 46 | 70 | 98.8959% | ± 2.7316% | 99.9857% | 211.88 µs (± 86.53 µs) |

#### Policy Distribution Summary ($N = 5$ Independent Policies):
- **Macro-Mean Recovery Success:** **99.55%**
- **Inter-Seed Standard Deviation ($\sigma_{\text{policy}}$):** **0.47%**
- **Range:** [98.90%, 100.00%]
- **Macro-Mean Decision Latency:** **206.53 µs** ($\sigma = 9.33$ µs)

---

### 4.2 Scenario-Level Breakdown

| Scenario | Baseline Mean (%) | PPO Seed 42 | PPO Seed 43 | PPO Seed 44 | PPO Seed 45 | PPO Seed 46 | PPO Macro Mean (%) | Inter-Seed Std ($\sigma$) | Difference vs. Base |
|---|---|---|---|---|---|---|---|---|---|
| **Sudden Drift** | 100.00% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | **100.00%** | 0.00% | 0.00% |
| **Gradual Drift** | 100.00% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | **100.00%** | 0.00% | 0.00% |
| **Incremental Drift** | 100.00% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | **100.00%** | 0.00% | 0.00% |
| **Recurring Drift** | 100.00% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | **100.00%** | 0.00% | 0.00% |
| **Consumer Crash** | 100.00% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | **100.00%** | 0.00% | 0.00% |
| **High Latency** | **95.31%** (±7.5) | **100.0%** | **100.0%** | **96.37%** | **95.66%** | **92.27%** | **96.86%** | 3.26% | **+1.55%** |
| **Data Processing Failure**| 100.00% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | **100.00%** | 0.00% | 0.00% |

#### Scenario Analysis:
- In 6 out of 7 scenarios, there is a complete **ceiling effect**: both the Rule Engine and all trained PPO policies achieve 100.00% recovery success.
- In **High Latency**, policy variance emerges:
  - Seeds 42 and 43 learned to select actions with high success probabilities (e.g., `Restart Consumer` with 0.95 success prob), achieving 100% success across all 10 trials.
  - Seeds 44 and 45 occasionally selected `Scale Processing Resources` (0.80 success prob), achieving 96.37% and 95.66%.
  - Seed 46 selected `Scale Processing Resources` more frequently, achieving 92.27% (below the Rule Engine's 95.31%).

---

### 4.3 Statistical Comparison: Paired Wilcoxon Signed-Rank Tests per Seed

For each trained PPO policy, a two-sided Wilcoxon signed-rank test was conducted against the Baseline Rule Engine on the matched 70 evaluation trials:

| PPO Policy | Available Pairs ($N$) | Zero Diffs ($N_{\text{zero}}$) | Effective Pairs ($N_{\text{eff}}$) | Baseline Mean (%) | PPO Mean (%) | Wilcoxon $W$ | $p$-value | Significant ($\alpha=0.05$)? |
|---|---|---|---|---|---|---|---|---|
| **Seed 42** | 70 | 66 | 4 | 99.3302% | 100.0000% | 0.0 | 0.0656 | **NO** |
| **Seed 43** | 70 | 66 | 4 | 99.3302% | 100.0000% | 0.0 | 0.0656 | **NO** |
| **Seed 44** | 70 | 64 | 6 | 99.3302% | 99.4819% | 6.0 | 0.3387 | **NO** |
| **Seed 45** | 70 | 64 | 6 | 99.3302% | 99.3799% | 9.0 | 0.7505 | **NO** |
| **Seed 46** | 70 | 63 | 7 | 99.3302% | 98.8959% | 7.0 | 0.2325 | **NO** |

#### Statistical Interpretation:
1. **Loss of Significance when Correctly Decomposed:** In the submitted paper, an unaligned Wilcoxon test reported $p = 0.206$. In Phase 1's single-seed rerun with seed 42, $p = 0.004671$ was reported due to 10 trials exhibiting non-zero differences. In this full evaluation matrix, when each policy is tested individually across the 70 matched conditions, **none of the 5 seeds achieve $p < 0.05$**.
2. **Ceiling Dilution:** Because 63 to 66 of the 70 pairs are identical ties ($100\% - 100\% = 0$), the effective sample size $N_{\text{eff}}$ is only 4 to 7 pairs. With $N_{\text{eff}} \le 4$, the minimum achievable two-sided Wilcoxon $p$-value is $2 \times (1/2)^4 = 0.0625$, mathematically preventing significance at $\alpha = 0.05$.
3. **Scientific Conclusion for the Paper:** The PPO agent maintains high recovery capability across all training seeds (99.55% macro-mean), but claims of statistically significant superiority over the rule engine are not robust across training seeds and are driven entirely by action selection dynamics during High Latency events.

---

### 4.4 Hierarchical Variance Decomposition

Treating the 350 PPO evaluation trials in a two-level hierarchical model (Level 1: Evaluation trial within policy condition; Level 2: Training seed policy):
- **Total Variance ($\sigma^2_{\text{total}}$):** 3.173
- **Between-Policy Variance ($\sigma^2_{\text{policy}}$):** 0.217 (6.8% of total variance)
- **Within-Policy Trial Variance ($\sigma^2_{\text{trial}}$):** 3.034 (93.2% of total variance)
- **Intraclass Correlation Coefficient (ICC):**
  $$\text{ICC} = \frac{\sigma^2_{\text{policy}}}{\sigma^2_{\text{policy}} + \sigma^2_{\text{trial}}} = \frac{0.217}{0.217 + 3.034} = 0.0667$$

*Conclusion:* The policy-to-policy variation is modest ($\text{ICC} \approx 6.7\%$). The overwhelming majority of variance observed in Protocol B results from stochastic differences across trial evaluation conditions (particularly stochastic fault durations in High Latency), rather than instability in PPO policy training.

---

## 5. Automated Regression Test Suite

The automated test suite in `ADRIFT/tests/` was expanded with `test_phase2_regression.py`. All 17 unit and regression tests were executed:

```bash
cd ADRIFT
venv/bin/python3 -m unittest discover -s tests -p "test_*.py" -v
```

### Execution Log:
```text
test_stream_fingerprint_match_across_engines (test_phase2_regression.TestPhase2EvaluationMatrixProtocol) ... ok
test_training_seed_and_eval_seed_separation (test_phase2_regression.TestPhase2EvaluationMatrixProtocol) ... ok
test_seed_specific_model_loading (test_phase2_regression.TestPhase2TrainingConfigAndIsolation) ... ok
test_training_seed_isolation_and_no_overwriting (test_phase2_regression.TestPhase2TrainingConfigAndIsolation) ... ok
test_original_submitted_and_phase1_preserved (test_phase2_regression.TestPreservationOfPriorOutputs) ... ok
test_fault_monitor_dispatches_to_engine (test_protocol_b_regression.TestFaultRouting) ... ok
test_out_of_window_flagging (test_protocol_b_regression.TestMissingOrOutOfWindowInjections) ... ok
test_fixed_seed_reproducibility (test_protocol_b_regression.TestReproducibilityAndPairing) ... ok
test_paired_engines_receive_identical_stream (test_protocol_b_regression.TestReproducibilityAndPairing) ... ok
test_original_results_preserved (test_protocol_b_regression.TestResultPreservation) ... ok
test_all_seven_scenarios_inject_within_250_events (test_protocol_b_regression.TestScenarioInjectionSchedules) ... ok
test_injection_step_relative_to_trial_length (test_protocol_b_regression.TestScenarioInjectionSchedules) ... ok
test_system_fault_payloads_emitted (test_protocol_b_regression.TestScenarioInjectionSchedules) ... ok
test_decision_latency_is_positive_and_submillisecond (test_protocol_b_regression.TestTimingSeparation) ... ok
test_fast_simulation_disables_sleep_only_in_executor (test_protocol_b_regression.TestTimingSeparation) ... ok
test_models_exist (test_basic.TestPipelineBasics) ... ok
test_synthetic_event_generation (test_basic.TestPipelineBasics) ... ok

----------------------------------------------------------------------
Ran 17 tests in 3.574s

OK
```

All 17 tests passed with zero failures.

---

## 6. Artifact Inventory

All Phase 2 artifacts have been written to isolated directories without overwriting previous outputs:

* **Training Manifest:** `evaluation/results/camera_ready_phase2/all_seeds_training_manifest.json`
* **Isolated Checkpoints:**
  - `evaluation/results/camera_ready_phase2/training_seed_42/ppo_agent.zip` (SHA256: `ba8f2ca5...`)
  - `evaluation/results/camera_ready_phase2/training_seed_43/ppo_agent.zip` (SHA256: `1e93c47c...`)
  - `evaluation/results/camera_ready_phase2/training_seed_44/ppo_agent.zip` (SHA256: `b3be1e87...`)
  - `evaluation/results/camera_ready_phase2/training_seed_45/ppo_agent.zip` (SHA256: `8bfd1187...`)
  - `evaluation/results/camera_ready_phase2/training_seed_46/ppo_agent.zip` (SHA256: `fb4a0924...`)
* **Learning Curves:** `evaluation/results/camera_ready_phase2/training_seed_{seed}/learning_curve.csv`
* **Raw Matrix Trials (420 rows):** `evaluation/results/camera_ready_phase2/raw_phase2_trials.csv`
* **Seed Summary:** `evaluation/results/camera_ready_phase2/summary_by_training_seed.csv`
* **Scenario Breakdown:** `evaluation/results/camera_ready_phase2/scenario_level_breakdown.csv`
* **Wilcoxon Tests:** `evaluation/results/camera_ready_phase2/per_seed_wilcoxon_results.csv`
* **Statistical Analysis JSON:** `evaluation/results/camera_ready_phase2/phase2_statistical_analysis.json`
* **Prior Artifacts Preserved:**
  - `evaluation/results/results.csv` (original submitted manuscript baseline)
  - `evaluation/results/camera_ready_protocol_b/` (Phase 1 audit and benchmark outputs)
  - `main.tex` (untouched)

---

## 7. Reproduction Commands

To reproduce the Phase 2 training and evaluation:

```bash
cd $(git rev-parse --show-toplevel)
source venv/bin/activate

# 1. Run all regression tests
python3 -m unittest discover -s tests -p "test_*.py" -v

# 2. Train the 5 independent PPO seeds (100k timesteps each)
python3 ppo/multi_seed_trainer.py

# 3. Evaluate the 420-trial evaluation matrix and generate statistical summaries
python3 evaluation/phase2_evaluator.py
```

---

## 8. Phase 2 Completion Gate Checklist

- [x] **Phase 1 metrics and pairing validated:** Traced exact per-trial proportion formula and localized Wilcoxon effect to High Latency.
- [x] **At least three (five targeted) independent policies completed training:** Seeds 42, 43, 44, 45, 46 completed 100k timesteps each.
- [x] **Verifiable seed-specific artifacts and metadata:** Unique SHA-256 digests, manifests, and learning curves saved per seed.
- [x] **All models evaluated on the same reproducible scenario/input matrix:** 70 matched conditions, 420 trials, identical stream fingerprints.
- [x] **Raw results and scenario-level analysis available:** `raw_phase2_trials.csv`, `summary_by_training_seed.csv`, `scenario_level_breakdown.csv`.
- [x] **Statistical analysis distinguishes training-seed variability from trial variability:** Hierarchical decomposition reveals $\text{ICC} = 6.7\%$ with between-seed $\sigma = 0.47\%$.
- [x] **Regression tests executed and reported truthfully:** 17/17 tests passed in 3.574s.
- [x] **Results reproducible from documented commands:** Tested and verified end-to-end.
- [x] **Original manuscript and earlier raw results unchanged:** Baseline CSVs and LaTeX sources remain intact.

**Phase 2 Gate Status:** **PASS** — Ready to proceed to **Phase 3 (SHAP validity)**.
