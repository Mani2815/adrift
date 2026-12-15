# Phase 2B-1 Episode Definition

## Episode Semantics
In the current implementation of ADRIFT, a single recovery event strictly triggers a single recovery action.

Specifically:
- In `RecoveryEngine.handle_drift_event()` and `RecoveryEngine.handle_fault()`, there is no retry loop or multi-action sequence within a single trigger episode.
- The Engine selects exactly one action via the Rule Engine or PPO Agent.
- It executes that one action via `RecoveryExecutor`.
- The success or failure of that action is evaluated immediately.
- The episode concludes after this single action execution.

Therefore, for the purpose of Phase 2B-1 timing metrics:
- **Episode Start:** The exact timestamp when `handle_drift_event` or `handle_fault` is invoked (the trigger).
- **Episode Completion:** The exact timestamp immediately after `RecoveryExecutor.execute(action)` returns.
- **End-to-End Recovery Time:** Episode Completion Timestamp - Episode Start Timestamp.

Because there are no sequential actions within a single episode in this architecture, the End-to-End Recovery Time is simply the sum of the Decision Latency and the Action Execution Latency (plus minor method-call overhead).
