# Final Protocol B Reuse Audit

- **Independence from dataset**: The script `ADRIFT/evaluation/experiment_runner.py` completely relies on `FaultSimulator` which programmatically generates fault events. It never imports `DatasetAdapter` or reads from the CICIDS-2017 / Electricity CSV files.
- **Independence from legacy preprocessing**: Because it uses `FaultSimulator`, it bypasses any dataset-specific preprocessing logic or dataset subsetting (such as the old 10% subset).
- **Independence from SQLite state**: The simulator loop evaluates isolated 250-event episodes per trial and tracks metrics via the in-memory `RecoveryEngine` metrics dictionary, ensuring independence from historical SQLite tables across trials.
- **Decision**: PASS. The Protocol B results (Rule = 97.17%, PPO = 99.29%, p = 0.206) are scientifically and computationally independent of the dataset changes in Protocol A. They accurately represent the controlled fault-injection recovery benchmark and are safe to reuse.
