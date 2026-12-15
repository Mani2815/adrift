# Phase 1F — Rule Engine Threshold Audit

## Executive Summary

**Conclusion: All thresholds are explicit constants in code. No evidence of tuning, inheritance, or optimization. Thresholds appear to be arbitrary/manual design choices.**

---

## 1. Source Files Inspected

| File | Purpose |
|------|---------|
| `recovery/rule_engine.py` | **Primary source** - all decision thresholds |
| `recovery/fault_monitor.py` | Fault type mapping |
| `config/settings.py` | Configuration flags (no thresholds) |

---

## 2. Exact Thresholds Extracted

### 2.1 Drift Recovery Rules (`rule_engine.py`)

```python
def select_action_for_drift(self, drift_type, severity_score):
    # Rule 1: Sudden Drift + High Severity
    if drift_type == "Sudden Drift" and severity_score > 70:
        return "Retrain Model"

    # Rule 2: Gradual Drift + Low Severity
    if drift_type == "Gradual Drift" and severity_score < 50:
        return "Ignore Event"

    # Rule 3: Recurring Drift (any severity)
    if drift_type == "Recurring Drift":
        return "Rollback Previous Model"

    # Default fallback
    return "Retrain Model" if severity_score > 60 else "Ignore Event"
```

| Rule | Condition | Action | Threshold Values |
|------|-----------|--------|------------------|
| 1 | `drift_type == "Sudden Drift"` AND `severity_score > 70` | Retrain Model | Severity > 70 |
| 2 | `drift_type == "Gradual Drift"` AND `severity_score < 50` | Ignore Event | Severity < 50 |
| 3 | `drift_type == "Recurring Drift"` | Rollback Previous Model | None (unconditional) |
| Default | `severity_score > 60` | Retrain Model | Severity > 60 |
| Default | `severity_score ≤ 60` | Ignore Event | Severity ≤ 60 |

### 2.2 Fault Recovery Rules (`rule_engine.py`)

```python
def select_action_for_fault(self, fault_type):
    # Rule 4: Consumer Failure
    if fault_type == "Consumer Failure":
        return "Restart Consumer"

    # Rule 5: High Latency
    if fault_type == "High Latency":
        return "Scale Processing Resources"

    # Rule 6: Data Processing Failure
    if fault_type == "Data Processing Failure":
        return "Restart Consumer"

    return "Ignore Event"
```

| Rule | Fault Type | Action | Threshold |
|------|------------|--------|-----------|
| 4 | Consumer Failure | Restart Consumer | Exact match |
| 5 | High Latency | Scale Processing Resources | Exact match |
| 6 | Data Processing Failure | Restart Consumer | Exact match |
| Default | Any other | Ignore Event | — |

### 2.3 Fault Monitor Mapping (`fault_monitor.py`)

| Simulated Fault String | Mapped Fault Type |
|------------------------|-------------------|
| "CONSUMER_CRASH" | "Consumer Failure" |
| "HIGH_LATENCY" | "High Latency" |
| "PROCESSING_FAILURE" | "Data Processing Failure" |

---

## 3. Threshold Analysis

### 3.1 Are Thresholds Explicit Constants?
**YES.** All thresholds are hardcoded literals in `rule_engine.py`:
- `70` (Sudden Drift → Retrain)
- `50` (Gradual Drift → Ignore)
- `60` (Default → Retrain vs Ignore)

No configuration files, no environment variables, no computed values.

### 3.2 Were Thresholds Tuned?
**NO EVIDENCE.**
- No hyperparameter search code
- No optimization logs
- No ablation studies on thresholds
- No comments indicating empirical derivation

### 3.3 Were Thresholds Inherited?
**NO.** Not from literature, not from base classes, not from configuration.

### 3.4 Are Thresholds Arbitrary/Manual?
**YES.** They appear to be reasonable heuristic choices:
- 70/100 = "high severity" (top 30%)
- 50/100 = "moderate severity" (midpoint)
- 60/100 = default boundary (slightly above midpoint)

But no justification documented.

---

## 4. Decision Logic Gaps

### 4.1 Missing Rules
| Scenario | Current Behavior | Issue |
|----------|------------------|-------|
| Sudden Drift, severity ≤ 70 | Default → Ignore (if ≤60) or Retrain (if 61-70) | No specific rule |
| Gradual Drift, severity ≥ 50 | Default → Retrain (if >60) or Ignore (if 50-60) | No specific rule |
| Incremental Drift (any severity) | Default only | No specific rule |
| Scale Resources for drift | Never triggered | Only for High Latency fault |

### 4.2 Priority Conflicts
- Recurring Drift **always** → Rollback (even if severity > 70)
- But Sudden Drift + high severity → Retrain
- What if a drift is both Sudden AND Recurring? Classifier returns one type, so not an issue.

### 4.3 Severity Thresholds vs Severity Engine Output
From `severity_engine.py`:
- Low: 0-25
- Moderate: 26-50
- High: 51-75
- Critical: 76-100

Rule Engine thresholds:
- > 70 → Retrain (covers High + Critical)
- < 50 → Ignore (covers Low + most Moderate)
- > 60 → Retrain (covers upper Moderate + High + Critical)

**Alignment**: Reasonable but not perfectly aligned with severity levels.

---

## 5. Classification

| Issue | Classification |
|-------|----------------|
| Thresholds explicit | ✅ VERIFIED / NO ACTION |
| Thresholds untuned | 🟠 ANALYSIS REQUIRED (document as design choices) |
| Missing rules for Incremental/Sudden-low/Gradual-high | 🟠 ANALYSIS REQUIRED (document gaps) |
| No sensitivity analysis | 🔴 NEW EXPERIMENT REQUIRED (Phase 2) |

---

## 6. Recommended Documentation Addition

```latex
\subsection{Rule Engine Thresholds}
The Baseline Rule Engine uses the following deterministic thresholds, chosen as reasonable heuristic boundaries on the [0,100] severity scale:

\begin{itemize}
    \item \textbf{Sudden Drift + High Severity ($\delta > 70$)}: Retrain Model
    \item \textbf{Gradual Drift + Low Severity ($\delta < 50$)}: Ignore Event
    \item \textbf{Recurring Drift (any severity)}: Rollback Previous Model
    \item \textbf{Consumer Failure}: Restart Consumer
    \item \textbf{High Latency}: Scale Processing Resources
    \item \textbf{Data Processing Failure}: Restart Consumer
    \item \textbf{Default (other drift types)}: Retrain Model if $\delta > 60$, else Ignore Event
\end{itemize}

These thresholds were not optimized; sensitivity analysis is deferred to future work.
```
