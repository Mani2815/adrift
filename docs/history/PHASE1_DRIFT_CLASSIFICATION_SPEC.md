# Phase 1B — Drift Classification Forensic Audit

## Executive Summary

**Conclusion: The implementation defines a clear, deterministic classification logic with explicit thresholds. The manuscript's description is underspecified and should be updated to match the actual implementation.**

---

## 1. Source Files Inspected

| File | Purpose |
|------|---------|
| `consumer/drift_classifier.py` | Core classification logic (primary source) |
| `consumer/drift_detector.py` | Integration point, calls classifier |
| `config/settings.py` | Configuration flags (memory enabled) |

---

## 2. Exact Classification Logic (Pseudocode)

```python
def classify_drift(pre_drift_mean, post_drift_mean, steps_since_last, magnitude):
    # 1. RECURRING CHECK (highest priority)
    is_recurring = False
    if memory_enabled and len(historical_means) > 0:
        for hist_mean in historical_means[:-1]:  # Exclude immediate previous
            # Within 5% of historical state (with epsilon)
            if abs(post_drift_mean - hist_mean) < (0.05 * abs(hist_mean) + 1e-5):
                is_recurring = True
                break

    if is_recurring:
        return "Recurring Drift", 0.92

    # 2. RATE-BASED CLASSIFICATION (if not recurring)
    rate_of_change = abs(magnitude) / max(steps_since_last, 1)

    # Sudden Drift: High rate OR large magnitude in short time
    if rate_of_change > 0.5 or (abs(magnitude) > 15 and steps_since_last < 200):
        return "Sudden Drift", 0.95

    # Gradual Drift: Moderate rate OR moderate magnitude in medium time
    elif rate_of_change > 0.05 or (abs(magnitude) > 5 and steps_since_last < 1000):
        return "Gradual Drift", 0.82

    # Incremental Drift: Everything else (low rate, small magnitude, long time)
    else:
        return "Incremental Drift", 0.78
```

---

## 3. Threshold Table

| Condition | Threshold | Parameter |
|-----------|-----------|-----------|
| Recurring match tolerance | 5% + 1e-5 | `abs(post - hist) < 0.05 * |hist| + 1e-5` |
| Sudden: rate_of_change | > 0.5 | `abs(magnitude) / steps_since_last` |
| Sudden: magnitude + time | > 15 AND < 200 steps | `abs(magnitude) > 15` and `steps_since_last < 200` |
| Gradual: rate_of_change | > 0.05 | `abs(magnitude) / steps_since_last` |
| Gradual: magnitude + time | > 5 AND < 1000 steps | `abs(magnitude) > 5` and `steps_since_last < 1000` |
| Incremental | Default (else) | — |
| Memory window | 50 historical means | `historical_means` max length |
| Recurring check exclusion | Immediate previous | `historical_means[:-1]` |
| Intelligence cooldown | 50 steps | `steps_since_last < 50` skips classification |

---

## 4. Decision Order (Priority)

1. **Recurring Drift** — Checked FIRST, overrides all others
2. **Sudden Drift** — Checked second (high rate OR large magnitude + short time)
3. **Gradual Drift** — Checked third (moderate rate OR moderate magnitude + medium time)
4. **Incremental Drift** — Default fallback (everything else)

---

## 5. Recurring Drift Detection Details

- **Memory source**: `historical_means` list populated from classified drifts
- **Persistence**: In-memory only (not loaded from DB in current implementation — `_load_memory()` is a stub)
- **Comparison**: New `post_drift_mean` vs. all historical means **except the immediate previous**
- **Tolerance**: 5% relative difference + 1e-5 absolute epsilon
- **Confidence**: Fixed at 0.92 when recurring detected

---

## 6. Sudden vs Gradual vs Incremental Distinction

| Type | Primary Signal | Secondary Signal | Confidence |
|------|----------------|------------------|------------|
| Sudden | `rate > 0.5` | `magnitude > 15` AND `steps < 200` | 0.95 |
| Gradual | `rate > 0.05` | `magnitude > 5` AND `steps < 1000` | 0.82 |
| Incremental | Default (low rate, small magnitude, long interval) | — | 0.78 |

**Key insight**: The classification uses **OR logic** within each tier — a drift can be "Sudden" either because of high rate OR because of large magnitude in short time, whichever triggers first.

---

## 7. Fallback / Default Behavior

- If `memory_enabled = False`: Recurring check skipped entirely
- If `historical_means` empty: Recurring check skipped
- If no condition matches: **Incremental Drift** (confidence 0.78)
- Cooldown: If `steps_since_last < 50`, classification is **skipped entirely** (no drift type assigned, no severity computed)

---

## 8. Edge Cases

| Edge Case | Behavior |
|-----------|----------|
| `steps_since_last = 0` | `max(steps_since_last, 1)` prevents division by zero; rate = `abs(magnitude)` |
| First drift event (`last_drift_step = 0`) | `steps_since_last = 9999` passed to classifier → likely Incremental |
| Magnitude = 0 | Rate = 0 → Incremental (unless recurring) |
| Multiple matching conditions | **First match wins** (priority order above) |
| Recurring + Sudden both true | **Recurring wins** (checked first) |

---

## 9. Discrepancy with Manuscript

**Manuscript says:** "drift is categorised heuristically into: sudden, gradual, incremental, recurring"

**Implementation reality:**
- Explicit thresholds (not "heuristic" in the vague sense)
- Deterministic priority order
- Recurring detection uses 5% historical matching
- Rate-based classification with OR conditions
- Fixed confidence values per type

**Required manuscript addition (Methods section):**

> **Drift Classification Logic.** Detected drifts are classified into four categories using a deterministic priority rule set:
>
> 1. **Recurring Drift**: If the post-drift feature mean matches any historical mean (excluding the immediate predecessor) within 5% relative tolerance, the drift is classified as Recurring (confidence 0.92). Historical means are maintained in a rolling buffer of 50 most recent drift events.
>
> 2. **Sudden Drift**: If the rate of change |Δµ|/n > 0.5, or if |Δµ| > 15 occurring within 200 stream steps since the last drift, the drift is classified as Sudden (confidence 0.95).
>
> 3. **Gradual Drift**: If the rate of change |Δµ|/n > 0.05, or if |Δµ| > 5 occurring within 1,000 stream steps, the drift is classified as Gradual (confidence 0.82).
>
> 4. **Incremental Drift**: All remaining drifts (low rate, small magnitude, long inter-drift intervals) are classified as Incremental (confidence 0.78).
>
> A 50-step cooldown prevents repeated classification of the same drift event.

---

## 10. Classification Distribution (from dataset_drifts.csv)

| Dataset | Sudden | Gradual | Incremental | Recurring | Total |
|---------|--------|---------|-------------|-----------|-------|
| Electricity | 1 | 0 | 4 | 77 | 82 |
| CICIDS-2017 | 19 | 0 | 0 | 350 | 369 |

**Observation**: Both datasets are dominated by Recurring Drift (>93%). This is a consequence of:
1. The 5% recurring tolerance being relatively loose for stable processes
2. The cooldown (50 steps) causing many drifts to be skipped, leaving only well-separated events that often match historical means
3. CICIDS Flow Duration having a relatively stable distribution with recurring patterns

---

## 11. Classification

| Issue | Classification |
|-------|----------------|
| Manuscript underspecification | 🟡 CLARIFICATION ONLY |
| Implementation correctness | ✅ VERIFIED / NO ACTION |
| Recurring detection logic | ✅ VERIFIED / NO ACTION |
| Missing DB memory loading | 🟠 ANALYSIS REQUIRED (stub implementation) |
