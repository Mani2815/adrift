# Phase 2B-1 Timing Forensic Audit

## 1. Current Timing Path
In the existing framework, the `experiment_runner.py` script orchestrates the pipeline by executing 250 events per trial. When a fault or drift is triggered, `RecoveryEngine.handle_drift_event()` or `RecoveryEngine.handle_fault()` is invoked.
This engine first selects an action (either via the Baseline Rule Engine or the PPO Agent), then commands the `RecoveryExecutor.execute(action)` to perform the recovery.

## 2. The Bypass Point
At the very top of `evaluation/experiment_runner.py` (Line 8), the built-in `time.sleep` function is monkeypatched:
```python
time.sleep = lambda x: None
```
This forces all operational blocking delays anywhere in the framework to return instantaneously, which allows the simulation to complete rapidly but destroys any ability to measure real wall-clock elapsed time.

## 3. Decision Time Measurement
Currently, decision time is **not** explicitly measured. The pipeline measures the aggregate execution time of the entire 250-event loop (using `time.time()`), from which it computes throughput and average latency.
The actual decision latency (the time it takes for PPO inference or Rule Engine selection) is absorbed into the total pipeline duration but is never recorded per-event.

## 4. Action Execution Start and End
Action execution is isolated in `recovery_executor.py` within the `execute(action)` method.
- **Starts:** Line 15 (`start_time = time.time()`)
- **Simulated Delay:** Line 37 (`time.sleep(exec_time)`)
- **Ends:** Line 40 (`end_time = time.time()`)

## 5. Simulated Delays in Actions
Yes, actions currently have explicit simulated delays. Based on the selected action, `RecoveryExecutor` draws an `exec_time` from a uniform distribution (e.g., Retrain Model draws between 2.0 and 5.0 seconds). It then calls `time.sleep(exec_time)` to simulate the operational blocking work.

## 6. Independent Measurement Feasibility
Action execution and decision latency can be measured independently and safely without changing the recovery semantics. We can wrap the decision logic in `recovery_engine.py` (or within our new runner) with `time.perf_counter()` to capture decision latency, and similarly wrap the `executor.execute(action)` call to capture action execution latency.

## 7. What Must Remain Unchanged
- The existing `evaluation/experiment_runner.py` must retain its monkeypatch so the fast-forward baseline benchmark results (97.17% / 99.29% success, 0.00s MTTR) are untouched.
- The `time.sleep` delays in `RecoveryExecutor` must remain exactly as they are to serve as our simulated operational work.
- The Rule Engine logic and PPO policy models must be identical.

## 8. Exact Insertion Points for Real Timing Instrumentation
To achieve the goals of Phase 2B-1 without modifying the core files destructively, we will create a new runner: `evaluation/real_latency_experiment.py`.
This script will **not** monkeypatch `time.sleep`.
Because we need per-event fine-grained timing without modifying `recovery_engine.py` (which currently doesn't log decision time vs execution time separately to our desired CSV structure), we can either:
1. Subclass or tightly wrap `RecoveryEngine` in the new script to inject timing probes using `time.perf_counter()`.
2. Modify `RecoveryEngine` lightly to accept a custom `metrics_callback` or just rely on the new runner wrapping the generation of events. However, `RecoveryEngine` internally does both decision and execution in one go. We will inject decorators or monkeypatch `RecoveryEngine.handle_drift_event` and `handle_fault` locally in `real_latency_experiment.py` to intercept the decision and execution phases, capturing `timestamp_trigger`, `timestamp_decision`, `timestamp_action_start`, and `timestamp_action_end`.
