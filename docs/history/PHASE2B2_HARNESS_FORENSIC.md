# Phase 2B-2 Harness Forensic Analysis

## A. State Leakage

**1. Current State Lifecycle:**
The `DriftDetectionService` invokes the `DriftClassifier`, which relies on a SQLite repository (`ADRIFT/data/drift_history.db`) to persist historical drift classifications in order to detect "Recurring Drift". This database is initialized at the module level in `data/history_db.py`.

**2. Exact Files / Databases:**
- `ADRIFT/data/drift_history.db` (SQLite DB holding `classified_drifts`)
- `ADRIFT/data/drift_events.csv`
- `ADRIFT/data/recovery_history.csv`

**3. Why Configuration N affects Configuration N+1:**
In the original Phase 2B-2 runner, all 13 threshold configurations (910 total trials) were executed sequentially within a single Python process. The database was never cleared. As a result, Configuration N+1 inherited the accumulated historical drifts from Configuration N. This growing history artificially inflated the likelihood of the classifier returning "Recurring Drift", altering the sequence of selected actions, and consequently desynchronizing the RNG for `FaultSimulator` event generation.

**4. Exact Isolation Mechanism to Implement:**
Instead of running all sweeps in a single monolithic loop, the experiment harness will spawn a separate isolated subprocess for each configuration. Before the subprocess executes, the harness will forcibly delete the persistent state files (`drift_history.db`, `drift_events.csv`, `recovery_history.csv`) or dynamically mock the working directory. This guarantees that each configuration boots into a pristine, identical zero-state environment, exactly replicating the conditions under which the authoritative baseline started.

## B. Aggregation Mismatch

**1. Authoritative Benchmark Aggregation:**
The original benchmark calculates the final metric in `experiment_runner.py` via `metrics_engine.py`:
- For each trial, `success_rate = successful_recoveries / total_recoveries`.
- If `total_recoveries == 0`, `success_rate` defaults to `1.0`.
- This `success_rate` is returned rounded to two decimal places (e.g., `0.666` -> `0.67`).
- In `experiment_runner.py`, this fraction is multiplied by `100` to yield a percentage (e.g., `67.0%`).
- Finally, the pandas aggregation in `results.csv` averages these 70 trial-level percentages identically weighted.

**2. Sensitivity Runner's Calculation:**
The flawed sensitivity runner logged a flat list of `action` and `success` boolean values globally across all 70 trials for a given configuration. It then computed the mean of that flattened list (e.g., `sum(success) / count(actions) * 100`).

**3. The Exact Difference:**
The authoritative benchmark calculates the **mean of trial-level averages** (with intermediate rounding and 100% assignment for empty trials).
The Phase 2B-2 runner calculated the **global event-weighted average**.
These two mathematical operations are fundamentally different and yield ~97.17% vs ~95.14% respectively on the identical data stream.
