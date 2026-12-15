# Rule Precedence Verification

- **Authoritative Source File/Function**: `ADRIFT/evaluation/experiment_runner.py` (event loop) and `ADRIFT/recovery/rule_engine.py`
- **Exact Precedence**: The pipeline evaluates `fault_monitor.check_for_faults(event)` before `drift_detector.process_value(event["value"])`. Therefore, system faults are evaluated before drift classification. For drifts, the rule engine evaluates Sudden Drift, then Gradual Drift, then Recurring Drift, then Default.
- **Manuscript Statement**: "System-fault conditions are evaluated before statistical drift detection on each event. When a drift occurs, rules are evaluated in priority order: Sudden Drift ($\delta > 70$), Gradual Drift ($\delta < 50$), Recurring Drift, Default."
- **Status**: PASS
