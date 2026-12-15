# FINAL Protocol A & Supplementary Dataset Evaluation Provenance Audit

**Audit Date:** 2026-08-15
**Auditor:** Automated Forensic Pass — ADRIFT Final Protocol Consistency + Provenance Fix

---

## 1. Protocol A: Organic Drift Characterization

### CURRENT CODE SOURCE:
`ADRIFT/evaluation/dataset_runner.py` (Line 48: `settings.PPO_ENABLED = False # Use baseline for speed`)

### CURRENT OUTPUT SOURCE:
- `ADRIFT/evaluation/results/dataset_drifts.csv`
- `ADRIFT/evaluation/results/dataset_throughput.csv`
- `ADRIFT/evaluation/results/dataset_comparison_report.md`

### ENGINES ACTUALLY EVALUATED:
Baseline Rule Engine only (`settings.PPO_ENABLED = False`)

### DATASETS & SAMPLE SIZE:
- Electricity: Full dataset replay (45,312 rows)
- CICIDS-2017: Deterministic 10% subset replay (283,074 rows of 2,830,743 full records)

### PROTOCOL:
**Protocol A: Organic Drift Characterization**
Chronological replay of natural feature streams without synthetic fault injections, characterizing naturally occurring drift frequencies, types, and severity levels.

### RESULTS (Verified from `dataset_drifts.csv` & `dataset_throughput.csv`):
- **Electricity Drifts:** 82 total detected drifts
  - Recurring Drift: 77 (93.9%)
  - Incremental Drift: 4 (4.9%)
  - Sudden Drift: 1 (1.2%)
  - Gradual Drift: 0 (0.0%)
  - Throughput: 8,006.71 rows/s (reported as ~8,007 rows/s)
- **CICIDS-2017 Drifts:** 369 total detected drifts
  - Recurring Drift: 350 (94.9%)
  - Sudden Drift: 19 (5.1%)
  - Incremental Drift: 0 (0.0%)
  - Gradual Drift: 0 (0.0%)
  - Throughput: 8,016.07 rows/s (reported as ~8,016 rows/s)

---

## 2. Supplementary Dataset-Stream Evaluation (Cross-Dataset Recovery)

### CURRENT CODE SOURCE:
`ADRIFT/evaluation/per_dataset_breakdown.py` (`run_dataset_eval(dataset_name, system_type, max_rows=50000)`)

### CURRENT OUTPUT SOURCE:
- `ADRIFT/evaluation/results/per_dataset_results.csv`
- `ADRIFT/evaluation/results/ieee_tables_datasets.tex` (Table caption: *Separate Dataset-Stream Evaluation: Cross-Dataset Recovery Performance*)

### ENGINES ACTUALLY EVALUATED:
Both **Baseline Rule Engine** AND **PPO Agent**

### DATASETS:
- Electricity (`electricity`)
- CICIDS-2017 (`cicids2017`)

### PROTOCOL:
**Separate Supplementary Dataset-Stream Evaluation**
Single-pass stream replay on real dataset features up to row limit, assessing cross-dataset recovery performance for both engines. This is distinct from Protocol A (which is the full organic drift detector characterization evaluating only the Rule Engine) and Protocol B (which is the 140-trial multi-seed controlled fault-injection benchmark).

### RESULTS (Verified from `per_dataset_results.csv`):
- **Electricity:**
  - Baseline Rule Engine: Success Rate = 95.0%, Uptime = 100.0%, Computational Decision Latency = 0.00 s, Throughput = 8,065 rows/s
  - PPO Agent: Success Rate = 100.0%, Uptime = 100.0%, Computational Decision Latency = 0.00 s, Throughput = 4,762 rows/s
- **CICIDS-2017:**
  - Baseline Rule Engine: Success Rate = 92.0%, Uptime = 100.0%, Computational Decision Latency = 0.00 s, Throughput = 7,779 rows/s
  - PPO Agent: Success Rate = 100.0%, Uptime = 100.0%, Computational Decision Latency = 0.00 s, Throughput = 5,282 rows/s

---

## 3. Reconciliation & Manuscript Consistency

### MANUSCRIPT CONSISTENCY: PASS (RECLASSIFIED & RECONCILED)

1. **Protocol A Definition (Section III-F):**
   Updated to state clearly that Protocol A evaluates the Baseline Rule Engine for natural drift characterization across the 45,312 Electricity and 283,074 CICIDS-2017 records.
2. **Drift Count Attribution (Section IV-A):**
   Explicitly anchored under Protocol A: "Under Protocol A, the evaluation processed 45,312 Electricity records and a deterministic 10% subset (283,074 records)...".
3. **Per-Dataset Recovery Attribution (Section IV-G):**
   Reclassified from the erroneous "Protocol A" label to its verified identity: "In a separate supplementary dataset-stream evaluation, performance was disaggregated across the Electricity and CICIDS-2017 streams for both engines...".
4. **All Internal Contradictions Resolved:**
   Protocol A (Rule Engine only, full organic drift characterization) and the Supplementary Dataset-Stream Evaluation (both engines, cross-dataset transfer) are now mutually consistent and fully traceable to their respective code and CSV sources.
