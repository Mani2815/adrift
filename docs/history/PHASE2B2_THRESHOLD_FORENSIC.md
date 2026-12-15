# Phase 2B-2 Threshold Forensic

## 1. Current Baseline Thresholds
- **Sudden Drift:** `severity_score > 70` → Retrain Model
- **Gradual Drift:** `severity_score < 50` → Ignore Event
- **Default Fallback:** `severity_score > 60` → Retrain Model, otherwise Ignore Event.

## 2. Code Locations
- File: `ADRIFT/recovery/rule_engine.py`
- Method: `RuleEngine.select_action_for_drift(self, drift_type, severity_score)`
- Lines: 8, 12, 20.

## 3. Affected Rules & Scenarios
- **Sudden Drift Rule:** Applies only to the "Sudden Drift" scenario. If `severity_score <= 70`, it falls through to the Default Fallback rule.
- **Gradual Drift Rule:** Applies only to the "Gradual Drift" scenario. If `severity_score >= 50`, it falls through to the Default Fallback rule.
- **Default Fallback Rule:** Applies to "Sudden Drift" (if severity $\le$ 70), "Gradual Drift" (if severity $\ge$ 50), and "Incremental Drift". (Note: "Recurring Drift" is handled unconditionally by a Rollback rule on line 16).

## 4. Threshold Interactions
The thresholds are *interacting*:
- If Sudden Drift severity is 65 (which is $\le$ 70), it falls through to the default rule. The default rule checks if $65 > 60$. Since it is, it triggers `Retrain Model`. Thus, changing the Sudden Drift threshold to 80 while leaving the default at 60 means a Sudden Drift of 65 still triggers Retrain due to the default fallback.
- If Gradual Drift severity is 55 (which is $\ge$ 50), it falls through to the default rule. The default rule checks if $55 > 60$. Since it is not, it triggers `Ignore Event`.

Because of these explicit fall-through interactions, a full Cartesian product of `(sudden, gradual, default)` thresholds would yield many functionally identical configurations where the fallback rule overrides the specific rule (or vice-versa).
Therefore, a **One-Factor-At-A-Time (OFAAT)** sensitivity design is scientifically more appropriate to isolate the marginal effect of each threshold while holding the others at their baseline values.
