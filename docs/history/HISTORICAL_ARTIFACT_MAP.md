# Historical Artifact Map

| Artifact | Historical Source | Exact Location | Current Equivalent | Compatible? | Proposed Use |
|---|---|---|---|---|---|
| 1. Algorithm 1 | `main copy` & `adrift_v9_final` | Page 4 (copy), Page 3 (v9) | Algorithm 1 in `main.tex` | No (logic differs) | Rebuild Algorithm 1 in `main.tex` using current authoritative logic (system-fault first, Sudden, Gradual, Recurring, Default, Incremental fallback, 50-step cooldown, recurring 5% historical-mean match, 50-event buffer, sudden/gradual thresholds), but use the historical formatting structure. |
| 2. Detector ablation | `main copy` | Table X (page 7) | `ieee_tables_ablation.tex` | Yes (provenance verified) | Include a compact ablation result (since it matches the 1000-event single-injection protocol) to strengthen the 6-page draft. |
| 3. Recovery action distribution | `main copy` | Table XI (page 7) | `ieee_tables_recovery.tex` | No (aggregated) | Omit from main paper. Current data only provides aggregated frequency, not a strict Rule vs PPO breakdown. Stale historical values will not be used. |
| 4. Observed vs Simulated action distinction | `main copy` | Table XIII (page 7) | `ieee_tables_real_latency.tex` | Yes | Include compact table using Phase 2B-1 authoritative values (Ignore=0.10s, Rollback=1.84s, Restart=1.15s) and label mechanism as "Simulated operational realization". |
| 5. Dataset characterization | Both historical | Table II / IV | Table VIII / IX | Yes | Upgrade current dataset tables for better clarity (features, subsets, variance) without introducing stale numbers. |
| 6. Drift distribution visualization | Both historical | Figure 4 | Table V in current | Yes | Replace current Table V with a compact visualization (or keep table if space-constrained), using strictly the current authoritative counts (Electricity: S=1, G=0, I=4, R=77. CICIDS: S=19, G=0, I=0, R=350). |
| 7. PPO training curve | Both historical | Figure 7 | - | Yes | Include training curve for 100K timesteps (Seed 42) if compatible. |
| 8. Reward interpretation | Both historical | Eq. 3 text | Eq. 4 text | Yes | Keep current Eq. 4. Add 2-3 sentences explaining success reward, throughput/uptime bonuses, failure/downtime/latency penalties, from historical text. |
| 9. Full CICIDS characterization | `main copy` | N/A | Evaluated subset | No | Omit. Do not imply full-dataset validation. |
| 10. Architecture diagram | Both historical | Figure 1 | Figure 1 | Yes | Update current Figure 1 with the clearest visual from the historical PDFs, omitting any non-implemented components. |
| 11. Related Work | Both historical | Table I | `related_work_current.txt` | Yes | Update the Related Work section and compact table (5-6 rows) from historical, ensuring we only claim simulated prototype, decision-level auditability, drift-aware recovery, severity-conditioned recovery. |
