# Final Threshold Figure Audit

- **Raw x-values**: Extracted from `ADRIFT/evaluation/results/phase2b2_threshold_sensitivity/summary_stats_corrected.csv` under the `threshold_value` column.
- **Meaning of x-values**: They are the **actual threshold values** used by the rule engine, not normalized perturbations.
- **Baseline values**:
  - Sudden Sweep: 70
  - Gradual Sweep: 50
  - Default Sweep: 60
- **Actual perturbed thresholds**:
  - Sudden: 60, 65, 70, 75, 80
  - Gradual: 40, 45, 50, 55, 60
  - Default: 50, 55, 60, 65, 70
- **Exact plotting transformation**: No transformation is applied. Actual threshold values are plotted directly on the x-axis.
- **Manuscript interpretation**: The manuscript describes a "predefined ±10-point threshold perturbation envelope", which perfectly matches these actual threshold sweeps (e.g., 70 ± 10 gives 60 to 80).
- **Issue cause**: The previous plotting script attempted to filter by `sweep_parameter == 'sudden'` instead of `'Sudden Sweep'`, resulting in empty dataframes. Matplotlib's default empty axes range is -0.06 to +0.06, leading to the reported -0.04 to +0.04 tick labels. This has now been corrected.
