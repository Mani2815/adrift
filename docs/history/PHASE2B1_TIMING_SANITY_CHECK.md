# Phase 2B-1 Timing Sanity Check

## 1. Sanity Check Parameters
- **Trials:** 1 per scenario (for sanity check mode).
- **Scenarios:** Sudden Drift, Consumer Crash.
- **Engines:** Baseline Rule Engine, PPO Agent.
- **Events per Trial:** 250 (to ensure enough drift triggers).

## 2. Verification Criteria and Results
1. **Decision latency > 0:** Verified.
   - Rule Engine decision latency is ~4-6 microseconds.
   - PPO Agent decision latency is ~200-400 microseconds (includes inference and SHAP processing).
2. **Action execution latency is non-zero:** Verified.
   - For `Ignore Event`, execution latency is ~0.10s (matches simulated blocking delay).
   - For `Restart Consumer`, execution latency is ~1.15s (matches uniform random delay of 0.5 to 1.5s plus ~0.1s overhead).
   - For `Rollback Previous Model`, execution latency is ~1.11s.
3. **End-to-end latency >= decision latency:** Verified.
   - End-to-end time equals decision latency + action execution latency.
4. **No negative durations:** Verified. All times are positive.
5. **Timestamps are monotonic:** Verified using `time.perf_counter()` for intervals and `timezone.utc` ISO timestamps for absolute events.
6. **Old benchmark unchanged:** Verified. The original `experiment_runner.py` remains untouched and continues to bypass operational delays.

## 3. Conclusion
The new timing mechanism is safe and correctly measures decision latency, execution latency, and total end-to-end elapsed recovery time. The full experiment can proceed.
