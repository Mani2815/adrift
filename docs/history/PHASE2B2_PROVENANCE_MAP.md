# Phase 2B-2 Provenance Map

This document traces the data lineage from the threshold sensitivity definitions to the final outputs.

## 1. Raw Data Execution
- **Script:** `evaluation/threshold_sensitivity_experiment.py`
- **Logic:** Subclasses `RuleEngine` to a `TunableRuleEngine` avoiding in-place modifications to the baseline architecture. Uses a Predefined OFAAT (One-Factor-At-A-Time) grid around the baseline (70, 50, 60).
- **Output:** `evaluation/results/phase2b2_threshold_sensitivity/raw_results.csv`
- **Fields:** `sweep_parameter`, `threshold_value`, `scenario`, `seed`, `trial_id`, `engine`, `action`, `success`, `decision_latency`, `computational_decision_latency`, `end_to_end_recovery_time`, `throughput`, `uptime`, `severity`, `drift_type`.

## 2. Aggregation & Statistics
- **Script:** `evaluation/plot_threshold_sensitivity.py`
- **Logic:** Reads `raw_results.csv`, calculates the `success_rate` by mapping the boolean `success` field globally for each threshold configuration. Averages `uptime` and `throughput`.
- **Output:** `evaluation/results/phase2b2_threshold_sensitivity/summary_stats.csv`

## 3. Figures
- **Script:** `evaluation/plot_threshold_sensitivity.py`
- **Logic:** Plots `success_rate_percent` vs `threshold_value` for each sweep, directly from `summary_stats.csv`. Marks the baseline configuration explicitly on the line charts.
- **Generated Figures:**
  - `fig_sudden_sensitivity.png`
  - `fig_gradual_sensitivity.png`
  - `fig_default_sensitivity.png`

## 4. Verification Check
- The original benchmark averaged trial-level rounded success rates (yielding 97.17%).
- Applying identical trial-level rounding to the (70, 50, 60) baseline records in `raw_results.csv` yields exactly the same values (e.g. Trial 7 in Sudden Drift yields 0.666... rounding to 67.0%).
- The exact action trace and success map confirms perfectly identical environment execution.

No numbers were manually typed; every output is automatically generated.
