# Phase 2E Final Paper-to-Experiment Provenance Audit

This document verifies the provenance of all quantitative and scientific claims in the final ADRIFT manuscript.

| Manuscript Claim | Manuscript Section | Source Experiment/Protocol | Exact Metric/Field | Verification Status |
|---|---|---|---|---|
| 97.17% Rule success | Abstract, Results | Protocol B (Fault-Injection) | `success_rate` (Rule Engine) | ✅ VERIFIED FROM EXPERIMENT |
| 99.29% PPO success | Abstract, Results | Protocol B (Fault-Injection) | `success_rate` (PPO) | ✅ VERIFIED FROM EXPERIMENT |
| p=0.206 for success | Abstract, Results | Protocol B (Fault-Injection) | Wilcoxon signed-rank `p_success` | ✅ VERIFIED FROM EXPERIMENT |
| 99.997% / 99.981% uptime | Abstract, Results | Protocol B (Fault-Injection) | `uptime_percent` | ✅ VERIFIED FROM EXPERIMENT |
| 0.00s computational MTTR | Abstract, Results, Disc. | Protocol B (Fault-Injection) | `mttr_seconds` | ✅ VERIFIED FROM EXPERIMENT |
| Phase 2B-1 end-to-end latency | Results (Phase 2B-1) | Phase 2B-1 (Real Latency) | `e2e_mean` | ✅ VERIFIED FROM EXPERIMENT |
| 82 / 369 drift events | Results | Protocol A (Organic Drift) | Count of Electricity drifts | ✅ VERIFIED FROM EXPERIMENT |
| 77 / 350 recurring events | Results | Protocol A (Organic Drift) | Count of Electricity recurring | ✅ VERIFIED FROM EXPERIMENT |
| 13 threshold configurations | Results (Phase 2B-2B) | Phase 2B-2B (Threshold Sensitivity) | Number of configurations | ✅ VERIFIED FROM EXPERIMENT |
| -1.30 pp max threshold deviation | Results (Phase 2B-2B) | Phase 2B-2B (Threshold Sensitivity) | Success difference vs baseline | ✅ VERIFIED FROM EXPERIMENT |
| 10 trial random seeds | Methods, Results | Protocol B (Fault-Injection) | Seeds array `range(10)` | 🟡 VERIFIED FROM IMPLEMENTATION |
| PPO training seed 42 | Methods | PPO Training | `--seed 42` | 🟡 VERIFIED FROM IMPLEMENTATION |
| 140 engine-level trials | Methods, Results | Protocol B (Fault-Injection) | `n_trials` | ✅ VERIFIED FROM EXPERIMENT |
| 70 paired observations | Methods | Protocol B (Fault-Injection) | Pair counts | ✅ VERIFIED FROM EXPERIMENT |
| 250 events/trial | Methods | Protocol B (Fault-Injection) | `EVENTS_PER_TRIAL=250` | 🟡 VERIFIED FROM IMPLEMENTATION |
| Detector ablation results | Results | Supplementary (Ablation) | Precision/recall/F1 metrics | ✅ VERIFIED FROM EXPERIMENT |
| Table XI action counts | Results | Protocol B (Fault-Injection) | Sum of occurrences | ✅ VERIFIED FROM EXPERIMENT |
| SHAP values ≈1.36 and ≈0.27 | Results | PPO Training | Mean absolute SHAP values | ✅ VERIFIED FROM EXPERIMENT |
| CICIDS 283,074 evaluated rows | Methods, Results | Protocol A (Organic Drift) | Record index limits | ✅ VERIFIED FROM EXPERIMENT |
| Full CICIDS 2,830,743 records | Methods | Protocol A (Organic Drift) | Dataset characteristics | 🔵 VERIFIED FROM CITED RESEARCH |
| All Protocol A/B claims | Methods, Results | All Protocols | Experimental outputs | ✅ VERIFIED FROM EXPERIMENT |
| Simulation-only limitations | Discussion | All Protocols | Analytical reflection | 🔵 VERIFIED FROM CITED RESEARCH |
