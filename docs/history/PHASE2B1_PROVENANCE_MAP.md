# Phase 2B-1 Provenance Map

This document establishes the precise chain of evidence connecting the raw simulation outputs to the summary statistics and figures.

## 1. Raw Data Source
- **File:** `evaluation/results/phase2b1_real_latency/raw_results.csv`
- **Fields Logged:**
  - `timestamp_trigger`
  - `timestamp_decision`
  - `timestamp_action_start`
  - `timestamp_action_end`
  - `decision_latency_seconds`
  - `action_execution_latency_seconds`
  - `end_to_end_recovery_seconds`
  - `engine`, `scenario`, `seed`, `action`, `success`

## 2. Aggregation & Summary
- **Aggregation Script:** `evaluation/real_latency_experiment.py` (specifically `analyze_results()` function).
- **Summary File:** `evaluation/results/phase2b1_real_latency/summary_stats.csv`
- **Aggregation Logic:** Group by `[engine, scenario, action]`. Computes N, mean, std for decision latency, action latency, and end-to-end recovery time, along with 95% Confidence Intervals.

## 3. Figure Generation
- **Plotting Script:** `evaluation/plot_real_latency.py`
- **Generated Figures:**
  - `fig_A_decision_latency.png`: Plots `decision_latency_seconds * 1000` (ms) against `engine` using Seaborn boxplots.
  - `fig_B_action_latency.png`: Plots `action_execution_latency_seconds` against `engine`, separated by `action` (hue).
  - `fig_C_end_to_end_latency.png`: Plots `end_to_end_recovery_seconds` against `scenario`, separated by `engine` (hue).

## 4. Proposed Manuscript Claims
*Note: No manuscript changes have been made yet, per instructions.*

**Proposed Claim 1 (Decision vs Execution):**
"Under non-bypassed simulation, computational decision latency remained negligible (under 0.5 ms for both systems), while end-to-end recovery time was entirely dictated by the simulated operational delay of the chosen action."
- **Source:** `summary_stats.csv` (comparing `decision_mean` to `action_mean`).

**Proposed Claim 2 (Action-Specific Latency):**
"The PPO agent consistently selected 'Restart Consumer', resulting in a mean recovery time of ~1.15s, while the Rule Engine selected 'Ignore' (0.1s) for minor drifts and 'Rollback' (~1.8s) for critical failures."
- **Source:** `summary_stats.csv` (actions selected by engine and their corresponding `e2e_mean`).

**Proposed Claim 3 (Distinction from 0.00s Metric):**
"The previously reported 0.00s MTTR reflects pure computational overhead with bypassed delays. When operational delays are enforced, end-to-end MTTR aligns strictly with the structural delays of the recovery actions."
- **Source:** Direct comparative logic between Protocol B's artifactual MTTR and Phase 2B-1's wall-clock measurement.
