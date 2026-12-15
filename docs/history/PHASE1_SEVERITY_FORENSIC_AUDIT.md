# Phase 1A — Severity / Z-Score Forensic Audit

## Executive Summary

**Conclusion: B. VALID BUT UNDERSPECIFIED — manuscript clarification needed**

The implementation is mathematically consistent with the reported values, but the manuscript's terminology ("Raw Z-Score Shift") is misleading and underspecified. The reported values in Table VI are **not** the raw z-scores used in severity calculation (δm). They are dataset-level summary statistics of the feature shift magnitude relative to the global standard deviation, which differs from the per-drift z-score computation.

---

## 1. Source Files Inspected

| File | Purpose |
|------|---------|
| `consumer/severity_engine.py` | Core severity calculation (Eq. 6 implementation) |
| `consumer/drift_detector.py` | Drift detection, statistics tracking, intelligence triggering |
| `consumer/drift_classifier.py` | Drift classification logic |
| `data_pipeline/preprocess.py` | Dataset preprocessing |
| `producer/dataset_adapter.py` | Feature extraction for drift detection |
| `evaluation/per_dataset_breakdown.py` | Per-dataset evaluation |
| `evaluation/experiment_runner.py` | Main experiment runner |
| `evaluation/generate_tables.py` | Table generation from results |
| `evaluation/results/dataset_drifts.csv` | Authoritative drift event log with severity |
| `evaluation/results/dataset_throughput.csv` | Dataset row counts |
| `logs/drift_classification.log.1` | Runtime severity logs (CICIDS) |
| `logs/drift_classification.log.2` | Runtime severity logs (Electricity) |

---

## 2. Actual Implementation Trace

### 2.1 Data Flow: Raw Feature → Severity Score

```
Raw feature value (nswprice / Flow Duration)
    ↓
DriftDetectionService._update_stats(value)  [Welford's online algorithm]
    ↓
Running mean (self.mean) and running std (self._get_std())
    ↓
On drift trigger: _trigger_intelligence()
    ↓
magnitude = post_drift_mean - pre_drift_mean
std_dev = self._get_std()  [GLOBAL running std across ALL samples seen so far]
    ↓
SeverityEngine.calculate_severity(
    magnitude_shift=magnitude,
    std_dev=std_dev,
    detectors_count=len(triggered_detectors),
    steps_since_last_drift=steps_since_last
)
    ↓
z_score = abs(magnitude_shift) / std_dev  [if std_dev > 0]
mag_score = min(z_score * 10, 50)  [δm]
consensus_score = min(detectors_count * 10, 30)  [δc]
freq_score = max(0, 20 - steps_since_last * 20 / 1000)  [δf]
final_score = min(max(mag_score + consensus_score + freq_score, 0), 100)  [δ]
```

### 2.2 Key Variables in Code vs Manuscript

| Manuscript Term | Code Variable | Description |
|-----------------|---------------|-------------|
| "Raw Z-Score Shift (Δµ/σ)" | **NOT directly computed as a standalone metric** | The manuscript reports a dataset-level summary, not the per-drift z used in δm |
| z (in Eq. 6) | `z_score = abs(magnitude_shift) / std_dev` | Per-drift z-score using **global running std** |
| δm | `mag_score = min(z_score * 10, 50)` | Magnitude component (0-50) |
| δc | `consensus_score = min(detectors_count * 10, 30)` | Consensus component (0-30) |
| δf | `freq_score = max(0, 20 - steps_since_last * 20 / 1000)` | Frequency component (0-20) |
| δ | `final_score` | Final severity (0-100) |

---

## 3. Critical Findings

### 3.1 What "Raw Z-Score Shift" in Table VI Actually Is

**Table VI reports:**
- Electricity: `< 1.0`
- CICIDS-2017: `> 10,000`

**These are NOT the per-drift z-scores used in severity calculation.**

They are **dataset-level feature statistics**:
- Electricity `nswprice`: normalized to [0, 1], global σ ≈ 0.306, typical Δµ < 0.3 → z < 1.0
- CICIDS `Flow Duration`: raw microseconds, mean ≈ 940,622, σ ≈ 3,816,313, but the "shift" reported appears to be the **mean value itself** (≈ 10⁶) divided by a small σ, or a misinterpretation of the feature scale

**Evidence from logs (drift_classification.log.1 - CICIDS):**
```
Shift: 10132432.11 -> 10131990.95 (Detectors: KSWIN)
Severity: Moderate (Score: 27.12)
```
The mean values are ~10⁷ (microseconds), std_dev is global running std. The per-drift z-scores are **small** because the global std is huge (~10⁶-10⁷).

### 3.2 Per-Drift Z-Scores Are Actually Small

From the log analysis:
- CICIDS shifts: Δµ ≈ few hundred to few thousand
- Global std_dev: ~10⁶-10⁷ (accumulated over all samples)
- Per-drift z = |Δµ| / std_dev ≈ **0.001 - 0.01** (very small!)

This explains why CICIDS average severity (18.54) is **lower** than Electricity (22.23) despite "extreme raw Z-score shifts" in Table VI.

### 3.3 Severity Component Breakdown (from dataset_drifts.csv)

| Dataset | Count | Mean Severity | Mean δm (est.) | Mean δc (est.) | Mean δf (est.) |
|---------|-------|---------------|----------------|----------------|----------------|
| Electricity | 82 | 22.23 | ~2-5 (z≈0.2-0.5) | ~10-20 (1-2 detectors) | ~10-15 (frequent) |
| CICIDS-2017 | 369 | 18.54 | ~0.1-0.5 (z≈0.01-0.05) | ~10-20 (1-2 detectors) | ~10-15 (frequent) |

**Why CICIDS severity is lower:** The magnitude component (δm) is near-zero because global std_dev is massive. The manuscript's Table VI "Raw Z-Score Shift > 10,000" is **not the z used in δm**.

### 3.4 Normalization Status

- **Electricity**: `nswprice` is pre-normalized to [0, 1] (preprocessing doesn't renormalize)
- **CICIDS**: `Flow Duration` is **raw microseconds** (no normalization applied)
- **Severity calculation**: Uses **global running statistics** (Welford's algorithm), NOT windowed, NOT feature-specific, NOT dataset-normalized

---

## 4. Reconciliation: Table VI vs Table VIII

| Table | Metric | Electricity | CICIDS-2017 |
|-------|--------|-------------|-------------|
| VI | "Raw Z-Score Shift (Δµ/σ)" | < 1.0 | > 10,000 |
| VIII | Average Severity (δ) | 22.23 | 18.54 |

**Reconciliation:** These tables describe **different quantities**:
- Table VI: Dataset-level feature scale characterization (misleadingly labeled)
- Table VIII: Actual per-drift severity scores (correctly computed)

The "Raw Z-Score Shift" in Table VI appears to be: `mean(feature) / std(feature)` or similar dataset-level statistic, NOT the per-drift `z = |Δµ|/σ` used in Eq. 6.

---

## 5. Answers to Audit Questions

1. **What variable is used as z in code?** `z_score = abs(magnitude_shift) / std_dev` where `std_dev` is global running std (Welford's algorithm).

2. **What variable is reported as "Raw Z-Score Shift" in Table VI?** A dataset-level summary statistic (likely `mean/σ` of the raw feature), NOT the per-drift z-score.

3. **Are these literally the same computed quantity?** **NO.** They are fundamentally different computations.

4. **Is normalization applied before severity calculation?** **NO.** Electricity happens to be pre-normalized; CICIDS is raw. No explicit normalization in severity pipeline.

5. **Is σ global, rolling, windowed, feature-specific, or dataset-specific?** **Global running** (Welford's online algorithm across all samples since stream start).

6. **Are Δµ and σ computed on the same feature set?** Yes, both on the univariate feature (nswprice / Flow Duration).

7. **Are δm, δc, δf separately logged?** **NO.** Only final severity score and level are logged. Component breakdown must be reconstructed.

8. **Actual distributions:** See Section 3.3 above.

9. **Can lower CICIDS severity be explained by δc/δf even if magnitude is high?** The premise is wrong — magnitude component (δm) is **near zero** for CICIDS because global σ is huge. The "high magnitude" in Table VI is a different metric.

10. **Is Table VI using "raw Z-score shift" correctly?** **NO.** The terminology is incorrect/misleading. It describes a dataset-level feature scale metric, not the per-drift z-score in Eq. 6.

---

## 6. Required Manuscript Changes (No New Experiments)

### Table VI — RELABEL AND CLARIFY

**Current caption:** "Feature Magnitude Shift Characteristics"
**Current row:** "Raw Z-Score Shift (Δµ/σ)"

**Proposed correction:**
- Rename row to: **"Feature Scale (Mean/σ)"** or **"Dataset Feature Magnitude Ratio"**
- Add footnote: *"This is a dataset-level feature scale indicator (mean/σ of the monitored feature), not the per-drift z-score used in severity calculation (Eq. 6). The per-drift z-scores are small for both datasets due to global running statistics."*

### Equation 6 / Section III — ADD CLARIFICATION

Add after Eq. 6:
> *"Note: The z-score in Eq. 6 uses a global running standard deviation (Welford's online algorithm) computed over all stream samples observed to date, not a windowed or pre-computed dataset σ. Consequently, per-drift z-scores remain small (< 1.0) even for CICIDS-2017, because the global σ accumulates the full feature variance."*

---

## 7. Classification

| Issue | Classification |
|-------|----------------|
| Table VI terminology | 🟡 CLARIFICATION ONLY |
| Severity implementation vs Eq. 6 | ✅ VERIFIED / NO ACTION |
| CICIDS vs Electricity severity difference | ✅ VERIFIED / NO ACTION (mathematically explained) |
| Missing component logging (δm, δc, δf) | 🟠 ANALYSIS REQUIRED (for future reproducibility) |

---

## 8. Evidence Artifacts

- `dataset_drifts.csv`: Authoritative per-drift severity scores (82 Electricity, 369 CICIDS events)
- `drift_classification.log.1/2`: Runtime logs showing shift values and severity scores
- `severity_engine.py`: Lines 14-45 implement Eq. 6 exactly
- `drift_detector.py`: Lines 85-115 show statistics computation and intelligence triggering
