# Phase 1 Master Forensic Report

## ADRIFT — PHASE 1 FORENSIC VALIDATION + TARGETED FIXES

**Status: COMPLETE**

---

## 1. Severity / Z-Score Forensic Audit

**Report:** `docs/PHASE1_SEVERITY_FORENSIC_AUDIT.md`

### Summary
- **Conclusion: B. VALID BUT UNDERSPECIFIED**
- The implementation is mathematically consistent with reported values
- **Critical finding**: Table VI "Raw Z-Score Shift" is **not** the per-drift z-score used in Eq. 6
  - Table VI reports dataset-level feature scale (mean/σ of raw feature)
  - Eq. 6 uses per-drift z = |Δµ|/σ with **global running std** (Welford's algorithm)
  - CICIDS per-drift z-scores are actually tiny (~0.001-0.01) due to massive global σ
  - This explains why CICIDS avg severity (18.54) < Electricity (22.23) despite Table VI claiming ">10,000"

### Required Changes (No New Experiments)
| Change | Type |
|--------|------|
| Relabel Table VI row: "Raw Z-Score Shift (Δµ/σ)" → "Feature Scale (Mean/σ)" | 🟡 CLARIFICATION ONLY |
| Add footnote explaining difference from Eq. 6 z-score | 🟡 CLARIFICATION ONLY |
| Add clarification after Eq. 6 about global running statistics | 🟡 CLARIFICATION ONLY |

---

## 2. Drift Classification Logic

**Report:** `docs/PHASE1_DRIFT_CLASSIFICATION_SPEC.md`

### Summary
- **Conclusion: Implementation is deterministic with explicit thresholds; manuscript is underspecified**
- Priority order: Recurring → Sudden → Gradual → Incremental
- Recurring: 5% historical mean matching (rolling buffer of 50)
- Sudden: rate > 0.5 OR (magnitude > 15 AND steps < 200)
- Gradual: rate > 0.05 OR (magnitude > 5 AND steps < 1000)
- Incremental: default fallback
- 50-step cooldown prevents repeated classification

### Required Changes (No New Experiments)
| Change | Type |
|--------|------|
| Add explicit Methods section with pseudocode and thresholds | 🟡 CLARIFICATION ONLY |
| Document 5% recurring tolerance, rate thresholds, cooldown | 🟡 CLARIFICATION ONLY |
| Note: DB memory loading is stubbed (in-memory only) | 🟠 ANALYSIS REQUIRED |

---

## 3. Reward Function Audit

**Report:** `docs/PHASE1_REWARD_AUDIT.md`

### Summary
- **Conclusion: Manuscript Eq. 3 is INCOMPLETE (4 terms vs 8 in code)**
- Missing terms: Correct ignore (+20), Ignore critical penalty (-100), Throughput bonus (+30), Uptime reward (+20), Additional downtime penalty (-75)

### Required Changes (No New Experiments)
| Change | Type |
|--------|------|
| Replace Eq. 3 with corrected 8-term equation | 🟡 CLARIFICATION ONLY |
| Document reward shaping (throughput comparison) | 🟠 ANALYSIS REQUIRED |
| Document double failure penalty (-175 total) | 🟠 ANALYSIS REQUIRED |

---

## 4. MTTR / Recovery Time Reconstructability

**Report:** `docs/PHASE1_MTTR_FORENSIC_AUDIT.md`

### Summary
- **Conclusion: C. NO VALID RECONSTRUCTION — new experiment required**
- Table XI values are from **separate simulation** (`recovery_analysis.py`), not main experiments
- Main experiments mock `time.sleep = lambda x: None` → MTTR = 0.0s
- Actual logged latencies (recovery_history.csv) are 10-200x smaller than Table XI
- No detection/decision/verification latency measured

### Required Changes
| Change | Type |
|--------|------|
| Discard Table XI as "measured" data; relabel as "Supplementary Micro-Benchmarks" | 🟠 ANALYSIS REQUIRED |
| Report computational MTTR = 0.00s honestly (simulation artifact) | ✅ VERIFIED |
| **New Phase 2 experiment: Non-bypassed latency measurement** | 🔴 NEW EXPERIMENT REQUIRED |

---

## 5. Protocol A/B Mapping

**Report:** `docs/PHASE1_PROTOCOL_MAP.md`

### Summary
- **Conclusion: Two protocols conflated in manuscript without clear separation**
- **Protocol A**: Organic drift characterization (Electricity, CICIDS, Baseline only)
- **Protocol B**: Controlled fault-injection recovery benchmark (7 scenarios, 2 engines, 10 seeds)
- Table XI belongs to neither (separate simulation)
- Table XII is Protocol B on Protocol A datasets (only 1 trial each)
- Detector ablation is a third micro-protocol

### Required Changes (No New Experiments)
| Change | Type |
|--------|------|
| Add explicit Protocol A/B definitions in Methods | 🟡 CLARIFICATION ONLY |
| Relabel all tables with protocol tags | 🟡 CLARIFICATION ONLY |
| Disambiguate throughput metrics (rows/sec vs events/sec) | 🟡 CLARIFICATION ONLY |
| Label detector ablation and Table XI as supplementary | 🟡 CLARIFICATION ONLY |

---

## 6. Rule Engine Thresholds

**Report:** `docs/PHASE1_RULE_THRESHOLD_AUDIT.md`

### Summary
- **Conclusion: All thresholds are explicit hardcoded constants; no evidence of tuning**
- Drift rules: Sudden>70→Retrain, Gradual<50→Ignore, Recurring→Rollback, Default>60→Retrain
- Fault rules: Consumer→Restart, Latency→Scale, Processing→Restart, Default→Ignore
- Gaps: No specific rules for Incremental, Sudden-low, Gradual-high

### Required Changes
| Change | Type |
|--------|------|
| Document thresholds as design choices in manuscript | 🟠 ANALYSIS REQUIRED |
| Document missing rule coverage | 🟠 ANALYSIS REQUIRED |
| **Phase 2: Sensitivity analysis on thresholds** | 🔴 NEW EXPERIMENT REQUIRED |

---

## 7. PPO Seed / Experiment Structure

**Report:** `docs/PHASE1_EXPERIMENT_STRUCTURE_AUDIT.md`

### Summary
- **Conclusion: Manuscript claims accurate with one terminology nuance**
- PPO training seed = 42 ✅ (single run, 100K timesteps)
- 10 "evaluation seeds" = 10 trial random seeds (0-9) controlling stochasticity
- 7 scenarios × 250 events × 2 engines × 10 seeds = 140 trials ✅
- 70 paired observations ✅
- No multi-seed PPO training (manuscript correctly notes this)

### Required Changes (No New Experiments)
| Change | Type |
|--------|------|
| Clarify "environment/evaluation seeds" → "trial random seeds (0-9)" | 🟡 CLARIFICATION ONLY |

---

## 8. Scientific Discrepancies Found

| # | Discrepancy | Severity | Phase | Resolution |
|---|-------------|----------|-------|------------|
| 1 | Table VI "Raw Z-Score Shift" ≠ Eq. 6 z-score | HIGH | 1A | Relabel + clarify |
| 2 | Eq. 3 missing 4 reward terms | HIGH | 1C | Replace equation |
| 3 | Table XI not from main experiments | HIGH | 1D | Relabel + new experiment |
| 4 | Protocols A/B not separated | MEDIUM | 1E | Add definitions + relabel |
| 5 | Rule thresholds undocumented/untuned | MEDIUM | 1F | Document + Phase 2 sensitivity |
| 6 | "Evaluation seeds" terminology | LOW | 1G | Clarify wording |
| 7 | DB memory loading stubbed | LOW | 1B | Note in manuscript |
| 8 | Throughput metric mixing | LOW | 1E | Disambiguate in captions |

---

## 9. Required Phase 2 Experiments

| Experiment | Justification | Priority |
|------------|---------------|----------|
| **Non-bypassed latency measurement** (real MTTR) | Table XI invalid; MTTR=0.0 in experiments | 🔴 CRITICAL |
| **Rule threshold sensitivity analysis** | Thresholds arbitrary; no tuning evidence | 🔴 HIGH |
| **PPO multi-seed training** (3+ seeds) | Manuscript notes training-seed robustness not assessed | 🟠 MEDIUM |
| **Cross-dataset transfer (Table XII)** | Only 1 trial per dataset; needs 10 seeds | 🟠 MEDIUM |
| **Detector N=20 ablation** | Current ablation is n=1 trial | 🟡 LOW |
| **Random/Always-Ignore baselines** | Missing baseline comparisons | 🟡 LOW |

---

## 10. Changes Requiring NO New Experiment

| Change | Source Audit | Effort |
|--------|--------------|--------|
| Relabel Table VI row + footnote | 1A | Low |
| Add Eq. 6 clarification (global running stats) | 1A | Low |
| Replace Eq. 3 with full 8-term equation | 1C | Low |
| Add Protocol A/B definitions to Methods | 1E | Medium |
| Relabel all tables with protocol tags | 1E | Low |
| Disambiguate throughput in captions | 1E | Low |
| Label Table XI as "Supplementary Micro-Benchmarks" | 1D/1E | Low |
| Label detector ablation as supplementary | 1E | Low |
| Add drift classification Methods section | 1B | Medium |
| Document rule thresholds as design choices | 1F | Low |
| Clarify "evaluation seeds" terminology | 1G | Low |

---

## 11. Changes REQUIRING New Experiment

| Change | Source Audit | Experiment Needed |
|--------|--------------|-------------------|
| Valid end-to-end MTTR values | 1D | Non-bypassed latency measurement |
| Rule threshold optimization | 1F | Sensitivity analysis |
| PPO training-seed robustness | 1G | 3-seed PPO retraining |
| Table XII statistical validity | 1E | 10-seed cross-dataset runs |
| Detector ablation statistical validity | 1E | N=20 ablation runs |
| Baseline comparisons (Random/Ignore) | — | New baseline experiments |

---

## 12. Recommended Next Step

**IMMEDIATE (Phase 1 completion):**
1. Apply all "No New Experiment" changes to manuscript (LaTeX edits)
2. Update Table VI, Eq. 3, Eq. 6, Protocol definitions, table labels
3. Generate corrected PDF

**THEN (Phase 2):**
1. **Priority 1**: Run non-bypassed latency experiment (remove `time.sleep` mock, measure wall-clock MTTR)
2. **Priority 2**: Rule threshold sensitivity analysis
3. **Priority 3**: 3-seed PPO retraining for training-seed robustness
4. **Priority 4**: 10-seed cross-dataset evaluation (Table XII)
5. **Priority 5**: N=20 detector ablation, baseline comparisons

---

## Final Classification Summary

| Audit | Classification |
|-------|----------------|
| 1A Severity/Z-Score | 🟡 CLARIFICATION ONLY |
| 1B Drift Classification | 🟡 CLARIFICATION ONLY |
| 1C Reward Equation | 🟡 CLARIFICATION ONLY |
| 1D MTTR Reconstruction | 🔴 NEW EXPERIMENT REQUIRED |
| 1E Protocol Mapping | 🟡 CLARIFICATION ONLY |
| 1F Rule Thresholds | 🟠 ANALYSIS REQUIRED + 🔴 NEW EXPERIMENT |
| 1G PPO/Experiment Structure | 🟡 CLARIFICATION ONLY |

---

**PHASE 1 STATUS: COMPLETE**

All forensic audits completed. Repository/code is the source of truth. Manuscript corrections identified. Phase 2 experiments justified and prioritized.
