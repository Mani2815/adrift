# Phase 2B-2 Corrected Provenance Map

This document traces the data lineage of the corrected Phase 2B-2B Threshold Sensitivity experiment, executed under perfect state isolation.

## 1. Experimental Runner
- **Script:** `evaluation/results/phase2b2_threshold_sensitivity/full_corrected_runner.py`
- **Logic:** For each of the 13 OFAAT threshold configurations, the runner creates a fresh, isolated `drift_history.db` SQLite database inside a dedicated temporary directory (`state/<config_id>/`). This guarantees no drift memory leaks between sweeps.

## 2. Raw Output
- **File:** `evaluation/results/phase2b2_threshold_sensitivity/raw_results_corrected.csv`
- **Fields:** Configuration metadata, trial identifier, chosen action, boolean success, severity score, and latencies.

## 3. Aggregation & Summary
- **Helper Script:** `evaluation/results/phase2b2_threshold_sensitivity/authoritative_success_aggregation.py`
- **Logic:** Reads the raw output and mathematically replicates the original benchmark metric: grouping by trial, taking the mean boolean success per trial, assigning 100.0% to zero-action trials, rounding each trial to two decimal places, and taking the global mean of the 70 percentages.
- **File:** `evaluation/results/phase2b2_threshold_sensitivity/summary_stats_corrected.csv`

## 4. Visualization & Analysis
- **Script:** `evaluation/results/phase2b2_threshold_sensitivity/plot_corrected_sensitivity.py`
- **Output Figures:**
  - `fig_sudden_sensitivity_corrected.png`
  - `fig_gradual_sensitivity_corrected.png`
  - `fig_default_sensitivity_corrected.png`
- **Analytics:** Calculates the `delta_pp` relative to the established 97.17% baseline.

## 5. Traceability Check
All final outputs are completely reproducible directly from the execution of `full_corrected_runner.py` and `plot_corrected_sensitivity.py`. No results were manually entered. The baseline configuration `(70, 50, 60)` evaluated under this pipeline yields EXACTLY 97.1714...%, fully reconciling with the original benchmark.
