# Phase 1D — MTTR / End-to-End Recovery Time Forensic Audit

## Executive Summary

**Conclusion: C. NO VALID RECONSTRUCTION — a new non-bypassed latency experiment is required.**

The current Table XI values are **simulated/theoretical** (from `recovery_analysis.py`), not measured from actual experiments. The actual experiment runs have `time.sleep` mocked to zero, making MTTR = 0.0s. There is no existing evidence to reconstruct meaningful end-to-end recovery times.

---

## 1. Source Files Inspected

| File | Purpose |
|------|---------|
| `recovery/recovery_executor.py` | Action execution simulation (random.uniform latencies) |
| `recovery/metrics_engine.py` | MTTR computation |
| `recovery/recovery_engine.py` | Orchestration, logging |
| `evaluation/experiment_runner.py` | Main experiment loop (mocks sleep) |
| `evaluation/recovery_analysis.py` | **Generates Table XI** (simulated latencies) |
| `data/recovery_history.csv` | Actual logged recovery events |
| `evaluation/results/recovery_analysis.csv` | **Table XI source data** |

---

## 2. Critical Finding: Two Different Latency Measurements

### 2.1 Table XI (recovery_analysis.csv) — SIMULATED

| Action | Frequency | Mean Latency (s) | Success Rate | Source |
|--------|-----------|------------------|--------------|--------|
| Restart Consumer | 674 | 0.999 | 95.9% | Observed |
| Rollback Previous Model | 1371 | 2.001 | 92.3% | Observed |
| Retrain Model | 6 | 3.546 | 83.3% | Observed |
| Scale Processing Resources | 0 | 2.744 | 80.0% | Simulated |
| Ignore Event | 584 | 0.100 | 100.0% | Observed |

**How generated:** `recovery_analysis.py` runs 1,000 trials per action with **mocked time** (using `unittest.mock.patch` on `time.time` and `time.sleep`). The latencies come from `RecoveryExecutor.execute()` which uses `random.uniform()` ranges.

### 2.2 Actual Experiment Runs (recovery_history.csv) — REAL EXECUTION (but sleep mocked)

| Action | Count | Mean Latency (s) | Success Rate |
|--------|-------|------------------|--------------|
| Rollback Previous Model | 27,385 | **0.011** | 90.3% |
| Ignore Event | 1,152 | **0.060** | 100% |
| Restart Consumer | 996 | **0.509** | 98.3% |
| Retrain Model | 6 | **0.477** | 66.7% |

**Key discrepancy:** Actual logged latencies are **10-200x smaller** than Table XI because:
- `experiment_runner.py` monkeypatches `time.sleep = lambda x: None` (line 11)
- `RecoveryExecutor.execute()` calls `time.sleep(exec_time)` but it's a no-op
- `actual_time = end_time - start_time` ≈ 0 (microseconds)

### 2.3 Reported MTTR in Experiments (results.csv) — ZERO

```
mttr = 0.0 for ALL 140 trials
```

Because `MetricsEngine.record_recovery()` uses `execution_time` from `RecoveryExecutor.execute()`, which returns `actual_time ≈ 0` when sleep is mocked.

---

## 3. Can End-to-End Recovery Time Be Reconstructed?

### 3.1 What "End-to-End Recovery Time" Would Mean

```
End-to-End Recovery Time =
  Detection Latency (drift detection → trigger)
+ Decision Latency (rule engine / PPO inference)
+ Action Execution Latency (RecoveryExecutor)
+ Verification Latency (confirm recovery)
```

### 3.2 What Evidence Exists

| Component | Evidence | Status |
|-----------|----------|--------|
| Detection Latency | Not logged separately | ❌ Missing |
| Decision Latency | 0.00s (instantaneous in code) | ⚠️ Trivial |
| Action Execution | Table XI (simulated) vs History (mocked) | ❌ Conflicting |
| Verification Latency | Not implemented | ❌ Missing |

### 3.3 Recovery Episode Structure

From `recovery_engine.py`:
- Each drift/fault trigger → **exactly one** recovery action
- No sequential actions per episode (single action per trigger)
- `handle_drift_event()` and `handle_fault()` each select and execute ONE action

From `recovery_history.csv`: 29,539 recovery events, each with one action.

---

## 4. Why Table XI Cannot Be Used for End-to-End MTTR

| Issue | Explanation |
|-------|-------------|
| **Simulated, not measured** | `recovery_analysis.py` runs separate simulation with mocked time |
| **Different distributions** | Table XI: Rollback=2.0s; Actual history: Rollback=0.011s |
| **Sleep mocked in experiments** | Actual experiments have 0.0s MTTR |
| **No detection/decision latency** | Not measured or logged |
| **Scale Resources = 0 frequency** | Never triggered in actual runs (simulated only) |

---

## 5. Defensible Metric: Action-Conditioned Recovery Latency

Since exact end-to-end reconstruction is impossible, the only defensible metric from existing evidence is:

> **Action-Conditioned Recovery Latency (ACRL)**: The simulated execution latency of a recovery action *conditional on that action being selected*, as characterized in Table XI.

**But**: Even this is problematic because Table XI latencies don't match actual logged latencies.

### Recommended Approach

1. **Discard Table XI as "measured" data** — it's a separate simulation
2. **Report computational MTTR = 0.00s** (honest about simulation bypass)
3. **Add explicit disclaimer**: *"Action execution latencies in Table XI are from a separate micro-benchmark simulation (recovery_analysis.py) with mocked time, not from the main experimental evaluation where sleep was bypassed for throughput."*
4. **For real MTTR**: Require new experiment with `time.sleep` **enabled** and wall-clock measurement

---

## 6. Classification

| Issue | Classification |
|-------|----------------|
| Table XI validity | 🔴 NEW EXPERIMENT REQUIRED |
| MTTR = 0.0 in experiments | ✅ VERIFIED / NO ACTION (known simulation artifact) |
| End-to-end reconstruction | 🔴 NEW EXPERIMENT REQUIRED |
| Action-conditioned latency | 🟠 ANALYSIS REQUIRED (redefine metric with caveats) |

---

## 7. Required Phase 2 Experiment

**New Experiment: Non-Bypassed Latency Measurement**

```python
# In experiment_runner.py, REMOVE:
# time.sleep = lambda x: None

# Add wall-clock timing:
import time
start = time.perf_counter()
# ... process 250 events ...
end = time.perf_counter()
wall_clock_mttr = (end - start) / num_recoveries
```

**Measure:**
- Wall-clock MTTR per scenario × system
- Detection-to-action latency breakdown
- Action execution time (real, not mocked)
- End-to-end recovery time per episode

**Sample size:** 10 seeds × 7 scenarios × 2 systems = 140 trials (same structure)
