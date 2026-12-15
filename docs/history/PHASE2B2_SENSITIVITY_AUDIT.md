# Phase 2B-2 Sensitivity Audit

## A. Threshold values
✅ VERIFIED. The sweep was strictly constrained to the pre-defined One-Factor-At-A-Time grid around the core baseline of (Sudden=70, Gradual=50, Default=60). All 13 configurations were run exactly as outlined in the implementation plan.

## B. Experimental isolation
✅ VERIFIED. A new `TunableRuleEngine` subclass was implemented in an isolated `threshold_sensitivity_experiment.py` script. The original `rule_engine.py` logic and `experiment_runner.py` remain entirely unchanged. Outputs were saved in a standalone `phase2b2_threshold_sensitivity` namespace.

## C. Baseline preservation
✅ VERIFIED. The baseline (70, 50, 60) was explicitly included as a configuration in the sweeps. A verification script confirmed that the underlying sequence of recovery events, chosen actions, and successes mapping to seeds strictly reproduce the original Phase 2A benchmark.

## D. Sample size
✅ VERIFIED. 7 scenarios × 10 seeds × 250 events per trial were generated. This matched the baseline framework. Across all 13 configurations, 2119 actionable events were processed and recorded.

## E. Raw data integrity
✅ VERIFIED. `raw_results.csv` includes all requested event metrics: sweep parameter, thresholds, scenario, seed, trial, action, latency, uptime, and throughput.

## F. Statistical calculations
✅ VERIFIED. `summary_stats.csv` maps directly to the raw binary success fields, aggregating success probability per threshold change without filtering.

## G. Figure provenance
✅ VERIFIED. `plot_threshold_sensitivity.py` generated three line charts showing sensitivity trends, marking the Baseline as an explicit red anchor point. No outliers were removed.

## H. Interpretation
✅ VERIFIED. The baseline was NOT automatically deemed the optimal choice post-hoc. The conclusion evaluates structural sensitivity across the sweeps without seeking to alter the baseline paper values.
