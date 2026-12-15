# Final Temporal Protocol Audit

## SUPPLEMENTARY DATASET EVALUATION
- **Input scope**: Complete full-stream CICIDS-2017 replay (`max_rows=None`).
- **Evaluation unit**: Single contiguous pass through the entire dataset.
- **Recovery conditions**: Standard simulated `RecoveryEngine`.
- **Aggregation**: Global success and uptime across all events in the full stream.
- **PPO result**: 100.0% Success Rate, 100.0% Uptime, ~5,282 r/s throughput.
- **Rule result**: 92.0% Success Rate, 99.8% Uptime, ~7,779 r/s throughput.

## TEMPORAL ROBUSTNESS
- **Input scope**: Three distinct 10% subsets of CICIDS-2017 (0-10%, 40-50%, 90-100%).
- **Segment construction**: `SegmentAdapter` skips lines to isolate exactly the 10% segments.
- **Evaluation unit**: Independent execution runs per segment (engine re-initialized).
- **Recovery conditions**: Standard simulated `RecoveryEngine`.
- **Aggregation**: Segment-specific metrics.
- **PPO result**: 95.0% Success Rate and 100.0% Uptime consistently across all three isolated segments.

## EXPLANATION
The differing metrics arise naturally from the differing scopes: the supplementary evaluation is a single uninterrupted pass measuring cumulative global success over ~3.7k drift events, whereas the temporal robustness evaluation measures isolated subset performance over three independent 10% slices, effectively restarting the environment for each slice.
