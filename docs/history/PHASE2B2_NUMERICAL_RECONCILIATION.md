# Phase 2B-2 Numerical Reconciliation Report

## 1. Authoritative Baseline
- **Baseline Rule Thresholds:** Sudden = 70, Gradual = 50, Default = 60
- **Original Baseline Success Rate:** 97.17%

## 2. Exact 13-Configuration Table
*Aggregation Note: The "Trial-Averaged Success Rate" replicates the original metric's behavior (averaging trial-level success rates rounded to two decimal places, assigning 100.0% to trials with no actions).*

| Sweep Type | Sudden | Gradual | Default | Trials | Actionable Events | Successful Events | Global Event Success Rate | Trial-Averaged Success Rate |
|---|---|---|---|---|---|---|---|---|
| Default | 70 | 50 | **50** | 70 | 143 | 136 | 95.10% | 96.70% |
| Default | 70 | 50 | **55** | 70 | 142 | 136 | 95.77% | 97.17% |
| Default | 70 | 50 | **60 (Baseline)** | 70 | 143 | 137 | 95.80% | 97.17% |
| Default | 70 | 50 | **65** | 70 | 144 | 138 | 95.83% | 97.17% |
| Default | 70 | 50 | **70** | 70 | 140 | 134 | 95.71% | 97.17% |
| Gradual | 70 | **40** | 60 | 70 | 142 | 135 | 95.07% | 96.81% |
| Gradual | 70 | **45** | 60 | 70 | 141 | 135 | 95.74% | 97.17% |
| Gradual | 70 | **50 (Baseline)** | 60 | 70 | 139 | 133 | 95.68% | 97.17% |
| Gradual | 70 | **55** | 60 | 70 | 142 | 136 | 95.77% | 97.17% |
| Gradual | 70 | **60** | 60 | 70 | 139 | 132 | 94.96% | 96.70% |
| Sudden | **60** | 50 | 60 | 70 | 137 | 131 | 95.62% | 97.17% |
| Sudden | **65** | 50 | 60 | 70 | 144 | 138 | 95.83% | 97.17% |
| Sudden | **70 (Baseline)** | 50 | 60 | 70 | 144 | 137 | 95.14% | 96.81% |
| Sudden | **75** | 50 | 60 | 70 | 139 | 133 | 95.68% | 97.17% |
| Sudden | **80** | 50 | 60 | 70 | 140 | 134 | 95.71% | 97.17% |

## 3. Baseline Reproduction Check
Does the Phase 2B-2 baseline configuration produce EXACTLY 97.17%? **NO.**
The values differ due to two compounding factors:
1. **Aggregation/Rounding:** The Phase 2B-2 report cited global event-weighted success (~95.14%), while the authoritative benchmark used trial-level averaged success with intermediate rounding to 2 decimal places.
2. **Experimental Contamination (State Leakage):** Even when applying identical trial-level rounding, the identical baseline configuration yielded different results across the experiment (Sudden 70 = 96.81%, Gradual 50 = 97.17%, Default 60 = 97.17%).

**Why it differs intrinsically:** The `DriftClassifier` relies on a persistent SQLite history database to detect "Recurring Drift". In the original benchmark, 70 trials execute on a fresh database. In Phase 2B-2, all 13 configurations (910 trials) executed sequentially without clearing the database. As the database grew, drift classifications shifted. This caused the rule engine to select different actions, consuming Python `random` calls differently, which inherently desynchronized the `FaultSimulator`'s event generation sequence for all subsequent events in a trial.

## 4. Aggregation-Method Comparison
The original 97.17% was calculated using **rounded trial-level averaging** (trials with zero actionable events default to 100.0%, and intermediate trial success fractions are rounded to two decimal places before the final mean is taken).
Phase 2B-2 originally utilized **global event-weighted aggregation**, omitting the trial structure and rounding semantics entirely.

## 5. Baseline-Relative Sensitivity
Calculated against the authoritative 97.17% baseline using the exact trial-level aggregation method:
- **Maximum absolute deviation:** 0.47 percentage points
- **Minimum deviation:** 0.00 percentage points
- **Maximum deviation (direction):** -0.47 percentage points (performance only decreased or remained flat).

## 6. Perturbation-Only Sensitivity
Among non-baseline configurations, performance ranged from 96.70% to 97.17% (a 0.47 percentage point range).

## 7. Statistical-Test Verification
The claim "no statistically significant inflection points or structural vulnerabilities" is **UNSUPPORTED**.
No formal statistical hypothesis test was performed. The claim was visually inferred from flat trendlines.
**Recommendation:** Replace the interpretation internally with "no formal statistical significance test was performed" and remove the significance claim.

## 8. Figure Verification
The generated figures (`fig_*_sensitivity.png`) plot the global event success rate (e.g., 95.14%) rather than the authoritative trial-level success rate (97.17%). Because of this aggregation mismatch, the red "Baseline" marker shown in the plots is strictly an internal artifact of the flawed experiment run and does not accurately represent the original paper's baseline.

## 9. Correct Scientific Interpretation
Due to the persistent database state leakage across sequential configurations, the generated events and classifications are not identical independent trials. The observed variations (0.00% to 0.47%) cannot be confidently attributed to the threshold parameters, as they fall entirely within the variance margin induced by the shifting database size and resulting RNG desynchronization.

## 10. Whether "ROBUST" remains justified
**INCONCLUSIVE**. The threshold sensitivity cannot be verified from this dataset because experimental isolation was violated.

## 11. Whether any rerun is required
Yes, scientifically, the sensitivity experiment must be redesigned to properly clear the SQLite state between configurations and accurately replicate the original aggregation logic. However, per instructions, no rerun will be executed at this time.

## 12. Recommended Manuscript Statement
Do not update the manuscript. The current sensitivity experiment results are invalid due to cross-configuration state contamination.
