# Phase 2E Global-Statistics Reset Audit

## 1. Objective
Verify whether the running statistics (Welford's algorithm) used for Z-score calculation in severity assessment are cleanly reset between independent dataset evaluations (Electricity vs CICIDS-2017) in Protocol A.

## 2. Implementation Investigation
- **Initialization Point**: The global statistics `self.count`, `self.mean`, and `self.m2` are initialized to zero inside the `__init__` constructor of `DriftDetectionService` (`ADRIFT/consumer/drift_detector.py`).
- **Dataset Replay Logic**: The primary Protocol A dataset evaluation script, `ADRIFT/evaluation/dataset_runner.py`, defines a `run_dataset(dataset_name)` function.
- **Reset Behavior**: For each dataset replay, `run_dataset()` instantiates a fresh `DriftDetectionService` object. Consequently, the running mean and variance used to calculate severity Z-scores start from zero for each stream.

## 3. Dataset Transition Behavior
In `dataset_runner.py`'s `main()` loop:
1. `run_dataset("electricity")` creates a new detector.
2. `extract_and_clear_db("Electricity")` exports intelligence and clears the database.
3. `run_dataset("cicids2017")` creates an entirely new detector.

## 4. Conclusion
**VERIFIED.** The running statistics used for severity normalization were independently initialized at the start of each dataset replay. There is zero state contamination between the Electricity and CICIDS-2017 evaluation streams. The manuscript can safely clarify this point.
