# Final Historical Integration Provenance Audit

This document serves as the formal provenance audit for the final 6-page IEEE manuscript of ADRIFT, ensuring compliance with the strict provenance requirement: **no historical number may enter the final paper without provenance.**

## 1. Verified Current Scientific Authority Data
The following numerical values and claims were sourced exclusively from the current, validated evaluation pipeline and artifacts:
* **Recovery Performance Metrics:** Sourced from `ADRIFT/evaluation/results/ieee_tables.tex` (Rule Engine vs PPO Agent success rates, MTTR, uptime).
* **Dataset Characteristics:** Sourced from the generated `adrift_macros.tex` and `ieee_tables.tex` (45,312 records for Electricity, 283,074 records for CICIDS-2017).
* **Drift Distributions:** Sourced from `adrift_macros.tex` (Electricity: 82 drifts, 93.9% recurring; CICIDS: 369 drifts, 94.9% recurring).
* **Ablation Results:** Sourced from `ADRIFT/evaluation/results/ieee_tables_ablation.tex` (ADWIN, DDM, KSWIN, OR-trigger false alarm rates and delay).
* **Latency Benchmarks:** Sourced from `ADRIFT/evaluation/results/ieee_tables_real_latency.tex` and `ieee_tables_recovery.tex` (MTTR latencies for actions like Restart, Rollback, Retrain, etc).
* **Statistical Significance:** Wilcoxon Signed-Rank Test p-values sourced from `adrift_macros.tex`.
* **Explainability (SHAP):** Global SHAP feature attributions for Severity Score and Drift Type sourced from `adrift_macros.tex`.

## 2. Material Recovered from Historical Drafts
The historical papers (`main copy` and `adrift_v9_final`) were used strictly as structural and qualitative source material, conforming to the absolute source hierarchy.
* **Architecture & Flow:** The text describing the ADRIFT architecture (multi-detector fusion, heuristic severity scoring, PPO reward functions) was adapted from the historical drafts.
* **Qualitative Explanations:** Interpretations of real-world latency, severity heuristics, and background positioning were adapted for prose quality.
* **Equations:** The threshold equations for Sudden, Gradual, and Incremental drifts, and the SHAP additive property equation, were recovered from the historical drafts.

## 3. Rejected Historical Values
The following historical elements were explicitly rejected and purged from the final manuscript to maintain scientific integrity and adhere to the 6-page limit:
* **Historical Performance Numbers:** Any hardcoded performance numbers (e.g., historical 98% accuracy claims) were replaced with dynamic macros mapping to the current evaluation outputs.
* **Redundant Figures/Tables:** Historical flowcharts, verbose rule tables, and training curves that duplicated information or exceeded space constraints were omitted.

## Conclusion
The final 6-page manuscript complies entirely with the Provenance Rule. All numeric performance claims are fully traceable to the current verified evaluation scripts and outputs. The historical drafts provided essential structural and descriptive scaffolding, but no unverified historical data was inserted into the final manuscript.
