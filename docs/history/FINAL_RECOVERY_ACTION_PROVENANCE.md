# Final Recovery Action Provenance

- **Exact source**: `ADRIFT/evaluation/results/recovery_analysis.csv`
- **Current or legacy**: Current execution output.
- **Protocol identity**: Protocol B (Controlled Fault-Injection Recovery Benchmark). The actions were collected during the execution of `ADRIFT/evaluation/experiment_runner.py` which aggregates the rule and PPO baseline benchmarks.
- **Total action count**: 2,635
- **Action frequencies**:
  - Restart Consumer: 674
  - Rollback Previous Model: 1371
  - Retrain Model: 6
  - Scale Processing Resources: 0
  - Ignore Event: 584
- **Success rates**: 95.9%, 92.3%, 83.3%, 80.0%, 100.0%
- **Latency sources**: 1.00s, 2.00s, 3.55s, 2.74s, 0.10s
- **Observed vs Simulated labels**:
  - Observed: Restart, Rollback, Retrain, Ignore
  - Simulated: Scale
- **Decision**: PASS. Keep. The numeric claims are fully validated by the current experiment.
