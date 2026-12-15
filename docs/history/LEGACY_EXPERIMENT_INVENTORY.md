# Legacy Experiment Inventory

This document catalogs the experiment outputs generated during the initial phases of the ADRIFT project (including the 6-page manuscript and the Electricity dataset). These results are now preserved in `ADRIFT/evaluation/results/legacy/`.

## Contents

- **`dataset_drifts.csv`**: Drift detection logs from Protocol A for both Electricity and the 10% CICIDS subset.
- **`per_dataset_results.csv`**: MTTR, Success Rate, Uptime and Throughput breakdown per dataset (Protocol A-2).
- **`results.csv`**: 140-trial baseline vs. PPO benchmark (Protocol B) across 7 fault scenarios.
- **`multi_seed_stats.csv`**: Averaged metrics across the 10 random seeds per fault scenario.
- **`recovery_analysis.csv`**: Breakdown of recovery action types taken by the engines.
- **`global_shap_importance.csv`**: SHAP values for the PPO agent's features.
- **`detector_ablation.csv`**: Output from the detector ablation study.
- **`ieee_tables_*.tex`**: LaTeX table fragments used in the 6-page manuscript.
- **`figures/` and `ieee_figures/`**: Plots generated for the 6-page paper.
- **`phase2b1_real_latency/` and `phase2b2_threshold_sensitivity/`**: Results from the sub-experiments.
- **`final_rerun_mttr/` and `final_rerun_ppo/`**: Results from specific targeted forensic reruns.

*Note: Since Protocol B uses synthetic fault injections (`FaultSimulator`) and not the dataset stream, the `results.csv` and `multi_seed_stats.csv` from Protocol B remain scientifically compatible with the 8-page paper and will be copied over to the main `results/` directory.*
