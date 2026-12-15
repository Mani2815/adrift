# MTTR Forensic Reconciliation

## 1. Original "0.00 s" Metric
- **What it was called:** Mean Time To Recovery (MTTR)
- **Why it was 0.00 s:** In the main experiment loop (`experiment_runner.py`), `time.sleep` was monkeypatched to a no-op (`lambda x: None`) to rapidly simulate the 140 evaluation trials. As a result, the time taken to execute the recovery action was effectively zero.
- **What it actually represents:** Pure computational decision latency (the time it takes for the Rule Engine or PPO Agent to select an action).

## 2. Phase 2B-1 Metric (Real Latency)
- **What it measures:** The true wall-clock time from the moment a trigger fires to the moment the simulated recovery action completes (with operational blocking delays enabled).
- **Does it support aggregate MTTR?** No.
- **Why?** The engines chose different actions (e.g., Rule Engine often chose "Ignore" which takes ~0.1s, while PPO chose "Restart Consumer" which takes ~1.15s). The difference in their end-to-end recovery times is purely an artifact of their chosen actions' hardcoded delays. An aggregate MTTR implies one engine is inherently faster at recovering the system, which is mathematically invalid here.

## 3. Best Presentation (Option C)
Since neither the mocked 0.00 s nor the action-dependent Phase 2B-1 times provide a mathematically sound, aggregate "MTTR" metric for direct engine comparison:

**RECOMMENDATION (Option C):**
Remove "MTTR" terminology entirely from the manuscript.
Report explicitly:
1. **Computational Decision Latency** (~0.00 s / ~11us for Rule, ~400us for PPO).
2. **Action Execution Latency** (dependent strictly on the chosen action, e.g., 1.15s for Restart).
3. **End-to-End Recovery Latency** (Decision Latency + Action Execution Latency, dominated entirely by execution).

## 4. Manuscript Check
Current manuscript states:
- Table III / VIII: "Computational MTTR (decision latency only, s) = 0.00" -> *Misleading, should be "Computational Decision Latency (s)"*
- Abstract: "0.00 s computational decision latency was separated from end-to-end wall-clock recovery latency" -> *Acceptable but "computational decision latency" is better than associating 0.00s with MTTR anywhere.*
