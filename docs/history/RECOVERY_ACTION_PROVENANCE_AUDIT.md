# Provenance Audit: Recovery Action Distribution

**Target:** `ADRIFT/evaluation/results/recovery_analysis.csv`

## Investigation
- **Historical Table Claims:** 2,635 total action instances. Restart = 674, Rollback = 1,371, Retrain = 6, Scale = 0, Ignore = 584.
- **Workspace Evidence:** `recovery_analysis.csv` (Aug 8) confirms these exact counts, success rates, and latencies.
- **Context:** Protocol B generated 140 engine-level trials over 250 events per trial (35,000 events total). The 2,635 recorded action instances correspond to the subset of events where drift was flagged and a recovery action was triggered during Protocol B. The latency/success rates for untriggered actions (e.g. Scale) were supplemented by isolated simulations, as explicitly noted in the text ("Simulated").
- **Result:** The distribution is fully supported by current experiment logs.

## Conclusion
**Decision: PASS**
- The recovery action distribution text is retained in the main paper. It is accurate and correctly contextualized against the experiment-runner benchmark.
