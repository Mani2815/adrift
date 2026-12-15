# Provenance Audit: Detector Ablation

**Target:** `ADRIFT/evaluation/results/detector_ablation.csv` and corresponding `ieee_tables_ablation.tex`

## Investigation
- **Historical Table Claims:** ADWIN only (0 false alarms, delay 44), DDM only (0.002, 4), KSWIN only (0.002, 9), Fusion (0.004, 8).
- **Workspace Evidence:** `detector_ablation.csv` present in current evaluation results (timestamp Aug 6).
- **Context:** The text correctly identifies this as a supplementary controlled single-injection evaluation ($n=1$ trial of 1,000 events), independent of Protocol B.
- **Result:** The data accurately reflects a valid supplementary micro-benchmark within the current repository state.

## Conclusion
**Decision: PASS**
- The ablation table is retained in the main paper. It is properly scoped as a supplementary synthetic evaluation, distinct from the main benchmark.
