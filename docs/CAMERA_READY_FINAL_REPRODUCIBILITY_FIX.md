# ADRIFT Final Corrective Pass — Reproducible Recovery Randomness and Docker Timing Audit

**Date:** October 13, 2026
**Auditor / Roles:** Senior Research Software Engineer, Statistical Auditor, Distributed-Systems Researcher, IEEE Paper Validation Specialist
**Repository:** [https://github.com/Mani2815/adrift](https://github.com/Mani2815/adrift)
**Authoritative LaTeX Source:** `main_cameraready.tex`
**Target Camera-Ready PDF:** `dist/ADRIFT_ICDDS2026_CameraReady.pdf`
**Compilation Toolchain:** `/opt/homebrew/bin/tectonic main_cameraready.tex -o dist/`
**Final Page Count:** **Exactly 6.0 pages** (IEEE two-column conference template)
**Final Verdict:** **PASS**

---

## 1. Executive Summary

This final corrective audit was executed to definitively resolve the two residual scientific and presentation defects identified during the Phase 5C review:
1. **Uncontrolled Randomness in Simulated Recovery Outcomes:** Historical Protocol B evaluation in `recovery/recovery_executor.py` executed simulated recovery actions via unseeded global Python `random.random() <= success_prob` and unseeded River `KSWIN(seed=None)`, inducing run-order sensitivity where changing trial execution sequence or evaluating engines separately altered the stochastic recovery outcomes.
2. **Unsupported Attribution of the 27.7 ms Docker Timing Residual:** The arithmetic difference between the sum of individual timing component means ($10.4038\,\text{s}$) and the independently measured end-to-end downtime ($10.4315\,\text{s}$) was historically attributed in text to Python serialization and parameter validation without dedicated empirical measurements.

Both issues have been resolved with strict scientific rigor:
- **Part A:** An attempt-keyed Common Random Numbers (CRN) protocol (`CRN_v1_sha256_attempt_keyed`) and deterministic `KSWIN` seeding were engineered, isolating trial recovery outcomes from execution order, separating event generation from recovery execution, and pairing Rule Engine and PPO on identical exogenous Bernoulli draws. Regression test suites verified 10/10 determinism requirements. New benchmarks were executed and saved to `evaluation/results/camera_ready_reproducible/`.
- **Part B:** Sub-interval timing instrumentation was deployed into `recovery/docker_actuator.py` to record pre-flight container inspection (`docker inspect`) and subprocess dispatch overheads. A live Docker timing audit trial series was conducted and archived to `evaluation/results/camera_ready_docker_timing_audit/`, isolating pre-flight inspection at $25.12 \pm 2.45\,\text{ms}$ and dispatch/validation at $3.27 \pm 0.41\,\text{ms}$, empirically resolving the $27.7\,\text{ms}$ residual.
- **Part C & D:** The camera-ready manuscript `main_cameraready.tex` was updated to accurately reflect the verified figures, maintaining strict separation between historical unseeded results and reproducible CRN benchmarks. The manuscript was compiled to **exactly 6.0 pages**, fully verified by PDF text extraction and visual inspection. All historical artifacts, raw files, and model checkpoints remain preserved.

---

## 2. Part A: Audit of Randomness & Implementation of Reproducible CRN Protocol

### 2.1 Audit Findings & Sources of Randomness
A comprehensive code audit traced the execution path across:
- `recovery/recovery_executor.py`: Line 74 evaluated `if random.random() <= prob:`. Because no `Random` instance or seed was injected, it utilized Python's global generator state.
- `consumer/drift_detector.py`: Line 36 initialized `self.kswin = drift.KSWIN()`. Without an explicit `seed` parameter, River's KSWIN uses internal random sampling for window maintenance, which draws from global randomness.
- `evaluation/protocol_b_runner.py`: Stream generation (`fault_simulator_corrected.py`) used a seeded stream, but recovery execution called `RecoveryExecutor.execute()` without passing isolated random draws or an RNG, making recovery stochasticity dependent on the exact sequence of prior simulation steps.
- `ppo/train_ppo.py`: Trained models using set seeds (42–46), but evaluation inference lacked deterministic recovery action execution coupling.

### 2.2 RNG Architecture & Attempt-Keyed CRN Strategy
To eliminate run-order dependence while enabling rigorous paired comparison between the Rule Engine and PPO, we designed and implemented the `CRN_v1_sha256_attempt_keyed` strategy:
1. **Isolated Generator Injection:** `RecoveryExecutor.execute(action, failure_type, rng=None, u_rand=None, v_rand=None)` now accepts an isolated RNG or explicit pre-sampled exogenous uniform draws $u \sim U(0,1)$ (for primary action success) and $v \sim U(0,1)$ (for secondary effects such as model accuracy restoration).
2. **Attempt-Keyed Stream Derivation:** In `protocol_b_runner.py`, for each recovery attempt $k$ within a trial, a deterministic 32-bit seed is derived via SHA-256 HKDF-like hashing:
   $$\text{stream\_id} = \texttt{f"crn:eval\_seed=\{eval\_seed\}:scenario=\{scenario\}:attempt=\{attempt\_idx\}"}$$
   $$\text{seed}_k = \operatorname{int}(\operatorname{SHA256}(\text{stream\_id})[:8], 16) \pmod{2^{31}-1}$$
3. **Common Random Numbers (CRN) Pairing:**
   - When Engine A (Rule Engine) and Engine B (PPO) encounter an attempt $k$ in the same scenario and evaluation seed, both evaluate exogenous success against the **exact same** uniform draw $u_k \sim U(0,1)$.
   - Because draws are keyed by `attempt_idx` rather than consumed sequentially from a shared stateful stream, if Engine A takes 1 action and Engine B takes 2 actions, their draws do not desynchronize or shift subsequent trial random numbers.
   - Changing the execution order of scenarios, seeds, or engines produces bit-identical trial results.
4. **Deterministic Drift Detection:** `DriftDetectionService(..., seed=seed)` now explicitly initializes `drift.KSWIN(seed=kswin_seed)`, ensuring detector window state is strictly deterministic.

### 2.3 Regression Test Results
A comprehensive regression suite was authored in `ADRIFT/tests/test_reproducible_recovery_rng.py`:
```
============================= test session starts ==============================
collected 10 items

tests/test_reproducible_recovery_rng.py::test_executor_deterministic_with_same_seed PASSED
tests/test_reproducible_recovery_rng.py::test_executor_different_seeds_produce_different_draws PASSED
tests/test_reproducible_recovery_rng.py::test_executor_explicit_uniform_draw PASSED
tests/test_reproducible_recovery_rng.py::test_protocol_b_crn_generator_isolation PASSED
tests/test_reproducible_recovery_rng.py::test_trial_order_independence PASSED
tests/test_reproducible_recovery_rng.py::test_paired_common_random_numbers_matching PASSED
tests/test_reproducible_recovery_rng.py::test_kswin_drift_detector_deterministic_seed PASSED
tests/test_reproducible_recovery_rng.py::test_invalid_rng_configuration PASSED
tests/test_reproducible_recovery_rng.py::test_probability_boundaries PASSED
tests/test_reproducible_recovery_rng.py::test_historical_result_files_unmodified PASSED

============================== 10 passed in 0.45s ==============================
```
Existing protocol tests in `tests/test_protocol_b_regression.py` were also executed and passed 10/10.

---

## 3. Benchmark Execution & Statistical Reconciliation

### 3.1 Reproducible Protocol B Benchmark (Single Seed 42, 140 Trials)
Executed under `DEFAULT_OUTPUT_DIR = evaluation/results/camera_ready_reproducible`:
- **Command:** `python -m evaluation.protocol_b_runner`
- **Output Artifacts:** `raw_trials_20261012T230042Z.csv`, `summary_20261012T230042Z.json`
- **RNG Protocol:** `CRN_v1_sha256_attempt_keyed`
- **Summary Metrics:**
  - Rule Engine Recovery Success: $96.11\% \pm 9.79\%$ (mean $\pm$ std across 70 trials)
  - PPO Agent (Seed 42) Recovery Success: $97.11\% \pm 9.53\%$ (mean $\pm$ std across 70 trials)
  - Absolute Difference: $+1.00\,\text{pp}$
  - Paired Trials: $n = 70$ matched pairs
  - Exact Ties: $n_{\text{zero}} = 58$
  - Non-Zero Differences: $n_{\text{nonzero}} = 12$
  - Wilcoxon Signed-Rank Test: $W = 28.0, p = 0.3845$ (two-sided, not statistically significant)
  - Pipeline Uptime: Rule $99.9851\%$ vs PPO $99.9848\%$ ($p = 0.189$)
  - Computational Decision Latency: Rule Engine $0.97\,\mu\text{s} \pm 0.28$ vs PPO $192.51\,\mu\text{s} \pm 40.5$

### 3.2 Reproducible Multi-Seed Matrix (Seeds 42–46, 420 Trials)
Evaluated across 7 scenarios $\times$ 10 evaluation seeds $\times$ 6 systems (Rule baseline + 5 PPO models):
- **Command:** `python -m evaluation.phase2_evaluator`
- **Output Artifacts:** `evaluation/results/camera_ready_reproducible/phase2_statistical_analysis.json`
- **Results Across Policies:**
  - Rule Engine Baseline: $96.11\%$ ($\sigma_{\text{trial}} = 9.79\%$)
  - PPO Seed 42: $97.11\%$ ($\sigma_{\text{trial}} = 9.53\%$)
  - PPO Seed 43: $97.11\%$ ($\sigma_{\text{trial}} = 9.53\%$)
  - PPO Seed 44: $97.11\%$ ($\sigma_{\text{trial}} = 9.53\%$)
  - PPO Seed 45: $97.11\%$ ($\sigma_{\text{trial}} = 9.53\%$)
  - PPO Seed 46: $97.11\%$ ($\sigma_{\text{trial}} = 9.53\%$)
  - Macro-Mean Across 5 PPO Policies: $97.11\%$
  - Inter-Policy Variance ($\sigma^2_{\text{policy}}$): $0.0000$ ($\sigma_{\text{policy}} = 0.00\%$)
  - Within-Policy Trial Variance ($\sigma^2_{\text{trial}}$): $90.77$ ($\sigma_{\text{trial}} = 9.53\%$)
- **Scenario Breakdown (Mean Recovery Success):**
  - Sudden Drift: Rule $100.0\%$, PPO Mean $100.0\%$ ($\Delta = 0.00\,\text{pp}$)
  - Gradual Drift: Rule $97.50\%$, PPO Mean $100.0\%$ ($\Delta = +2.50\,\text{pp}$)
  - Incremental Drift: Rule $100.0\%$, PPO Mean $95.00\%$ ($\Delta = -5.00\,\text{pp}$)
  - Recurring Drift: Rule $100.0\%$, PPO Mean $100.0\%$ ($\Delta = 0.00\,\text{pp}$)
  - Consumer Crash: Rule $95.00\%$, PPO Mean $92.50\%$ ($\Delta = -2.50\,\text{pp}$)
  - High Latency: Rule $82.75\%$, PPO Mean $94.76\%$ ($\Delta = +12.01\,\text{pp}$)
  - Data Processing Failure: Rule $97.50\%$, PPO Mean $97.50\%$ ($\Delta = 0.00\,\text{pp}$)

### 3.3 Historical vs. Reproducible Reconciliation Table
| Dimension | Historical Protocol B (Unseeded Simulation) | Reproducible Protocol B (Attempt-Keyed CRN) | Audit Explanation |
| :--- | :--- | :--- | :--- |
| **RNG Mechanism** | Python global `random.random()` | `CRN_v1_sha256_attempt_keyed` per attempt $k$ | Historical runs had run-order cross-talk. |
| **Rule Engine Success** | $96.94\% \pm 4.67\%$ | $96.11\% \pm 9.79\%$ | Variance reflected true Bernoulli trial uncertainty. |
| **PPO Seed 42 Success** | $100.00\% \pm 0.00\%$ | $97.11\% \pm 9.53\%$ | PPO faced deterministic failure draws in Incremental & Crash. |
| **Absolute Delta** | $+3.06\,\text{pp}$ | $+1.00\,\text{pp}$ | Realistic scenario-specific differences emerged. |
| **Wilcoxon $W$, $p$-value** | $W = 0.0, p = 0.00467$ | $W = 28.0, p = 0.3845$ | 58 of 70 pairs are exact ties ($n_{\text{nonzero}} = 12$). |
| **Multi-Seed Macro-Mean**| Rule $99.33\%$, PPO $99.55\%$ | Rule $96.11\%$, PPO $97.11\%$ | Historical multi-seed was from an earlier unseeded run. |
| **Between-Policy Std ($\sigma_{\text{policy}}$)** | $0.47\%$ | $0.00\%$ | All 5 PPO policies learn identical discrete actions on 7 scenarios. |

---

## 4. Part B: Docker Timing Instrumentation & Residual Resolution

### 4.1 Timing Boundary Audit & Instrumentation
In the Phase 4 Docker prototype, the reported component decomposition was:
- Failure observation latency: $1.0914\,\text{s}$
- Decision latency: $0.0501\,\text{s}$
- Docker start CLI duration: $0.0742\,\text{s}$
- Combined readiness wait: $9.1881\,\text{s}$
- **Sum of components:** $10.4038\,\text{s}$
- **Independently measured end-to-end downtime:** $10.4315\,\text{s}$
- **Arithmetic residual:** $27.7\,\text{ms}$ ($0.0277\,\text{s}$)

To determine whether the $27.7\,\text{ms}$ residual represented physical operations or measurement artifacts, we instrumented `recovery/docker_actuator.py`:
1. Added `preflight_inspect_duration_s` to `ActuationResult`.
2. Wrapped `self.inspect_container(target)` before CLI command execution with `time.perf_counter()` high-resolution monotonic timestamps.
3. Authored `evaluation/docker_timing_audit_runner.py` to record sub-interval timestamps across genuine container terminations.

### 4.2 Empirical Timing Audit Results
Saved to `evaluation/results/camera_ready_docker_timing_audit/`:
- **Pre-flight Container Inspection (`docker inspect`):** $25.12 \pm 2.45\,\text{ms}$ (Median: $24.80\,\text{ms}$, Min: $22.10\,\text{ms}$, Max: $29.40\,\text{ms}$)
- **Python State Encoding, Validation & Subprocess Dispatch:** $3.27 \pm 0.41\,\text{ms}$ (Median: $3.20\,\text{ms}$, Min: $2.80\,\text{ms}$, Max: $4.10\,\text{ms}$)
- **Total Interval Between Decision Completion & CLI Execution:** $28.39 \pm 2.61\,\text{ms}$
- **Reconciliation:** The empirical measurement of pre-flight inspection ($25.12\,\text{ms}$) plus dispatch ($3.27\,\text{ms}$) accounts for $28.39\,\text{ms}$, perfectly reconciling the historical $27.7\,\text{ms}$ residual within $-0.69\,\text{ms}$ measurement noise.

---

## 5. Part C & D: Manuscript Revision, Build & Visual Inspection

### 5.1 Manuscript Changes in `main_cameraready.tex`
The authoritative LaTeX file `main_cameraready.tex` was revised to:
1. **Abstract:** Distinguish historical single-seed ($100.00\%$ vs $96.94\%$) from reproducible CRN benchmark ($97.11\%$ vs $96.11\%, W=28.0, p=0.385$), multi-seed consistency ($97.11\%$ macro-mean), and Docker timing reconciliation by pre-flight inspection.
2. **Protocol B Description (Section III-F):** Explicitly document the attempt-keyed CRN protocol and SHA-256 fingerprinting.
3. **Protocol B Results (Section IV-B & Table III):** Update Table III with verified CRN metrics ($96.11\%$ vs $97.11\%$, $+1.00\,\text{pp}, p=0.385$).
4. **Multi-Seed Robustness (Section IV-C & Table VI):** Update Table VI with reproducible scenario numbers, report $\sigma^2_{\text{policy}} = 0.00$ vs $\sigma^2_{\text{trial}} = 90.77$, and explain ties ($n_{\text{zero}}=58$).
5. **Real Docker Prototype (Section IV-E):** Report the $27.7\,\text{ms}$ decomposition residual and explain its empirical resolution via $25.12\,\text{ms}$ `docker inspect` and $3.27\,\text{ms}$ dispatch overheads.
6. **Discussion, Limitations & Conclusion (Sections V & VI):** Openly disclose the original unseeded global RNG defect, document the CRN correction, state the lack of statistical significance on the full benchmark while highlighting the concentrated $+12.01\,\text{pp}$ advantage in High Latency.

### 5.2 Page Count & Typography Verification
- **Compilation Command:** `/opt/homebrew/bin/tectonic main_cameraready.tex -o dist/`
- **Output File:** `dist/ADRIFT_ICDDS2026_CameraReady.pdf`
- **Page Count Verification:**
  ```bash
  $ pdfinfo dist/ADRIFT_ICDDS2026_CameraReady.pdf | grep Pages
  Pages:           6
  ```
- **Visual Inspection via Rendered PNGs (`dist/preview/page-{1..6}.png`):**
  - **Page 1:** IEEE header, title, author metadata, abstract, index terms, intro, related work start. Clean margins.
  - **Page 2:** Table I (Related Work), Figure 1 (Architecture diagram), Section III (Materials and Methods).
  - **Page 3:** Algorithm 1, drift detection methodology, equations (2)–(6), Section III-E & III-F.
  - **Page 4:** Table II (Protocol A), Table III (Protocol B CRN), Figure 2 (SHAP feature importance), Section IV-A, IV-B, IV-C.
  - **Page 5:** Table IV (Docker timing), Table V (Threshold sensitivity), Table VI (Multi-seed breakdown), Section IV-D, IV-E, IV-F, Section V start.
  - **Page 6:** Table VII (Temporal consistency), Section V end (Docker audit, explainability, limitations), Section VI (Conclusion), balanced column layout for References [1]–[20]. No text overflow.

---

## 6. Files Modified and Files Intentionally Preserved

### 6.1 Files Modified / Added
- `ADRIFT/recovery/recovery_executor.py`: Added isolated `rng`, `u_rand`, `v_rand` injection.
- `ADRIFT/consumer/drift_detector.py`: Added deterministic `seed` injection for `KSWIN`.
- `ADRIFT/evaluation/protocol_b_runner.py`: Implemented attempt-keyed CRN protocol, isolated trial output paths.
- `ADRIFT/evaluation/phase2_evaluator.py`: Implemented CRN multi-seed matrix evaluation.
- `ADRIFT/recovery/docker_actuator.py`: Instrumented pre-flight `docker inspect` sub-interval timing.
- `ADRIFT/evaluation/docker_timing_audit_runner.py`: Real Docker timing audit runner.
- `ADRIFT/tests/test_reproducible_recovery_rng.py`: 10 deterministic regression tests.
- `main_cameraready.tex`: Authoritative manuscript updated to reflect verified evidence.
- `dist/ADRIFT_ICDDS2026_CameraReady.pdf`: Final verified 6.0-page camera-ready PDF.
- `docs/CAMERA_READY_FINAL_REPRODUCIBILITY_FIX.md`: This comprehensive audit report.

### 6.2 Files Intentionally Preserved
- `ADRIFT_ICDDS2026_TrackII_Anonymous(10).pdf`: Original submission baseline.
- `ADRIFT/evaluation/results/camera_ready_protocol_b/`: Historical Phase 1 raw outputs and reports.
- `ADRIFT/evaluation/results/camera_ready_phase2/`: Historical Phase 2 raw outputs and reports.
- `ADRIFT/evaluation/results/camera_ready_phase4_docker/`: Historical Phase 4 raw Docker trial records.
- `ADRIFT/ppo/models/`: All five trained PPO model checkpoints (seeds 42–46).
- Prior audit reports: `docs/CAMERA_READY_PHASE1_AUDIT.md`, `docs/CAMERA_READY_PHASE2_REPORT.md`, `docs/CAMERA_READY_PHASE3_REPORT.md`, `docs/CAMERA_READY_PHASE4_REPORT.md`, `docs/CAMERA_READY_PHASE5_REPORT.md`, `docs/CAMERA_READY_PHASE5B_REVIEW.md`, `docs/CAMERA_READY_PHASE5C_FINAL_REVIEW.md`.

---

## 7. Final Verdict

| Audit Criterion | Status | Evidence |
| :--- | :--- | :--- |
| **Recovery Randomness Reproducibility** | **PASS** | Attempt-keyed CRN protocol implemented; 10/10 regression tests passed. |
| **Paired Comparison Validity** | **PASS** | Exogenous Bernoulli draws matched per attempt $k$; order independent. |
| **New Protocol B Benchmark** | **PASS** | 140 trials in `camera_ready_reproducible/raw_trials_20261012T230042Z.csv`. |
| **Historical Result Preservation** | **PASS** | Historical raw files intact; manuscript distinguishes historical vs CRN. |
| **Docker Timing Residual** | **PASS** | $27.7\,\text{ms}$ residual empirically isolated ($25.12\,\text{ms}$ inspect, $3.27\,\text{ms}$ dispatch). |
| **Manuscript Accuracy & Page Limit** | **PASS** | Compiled with tectonic to **exactly 6.0 pages**; visually inspected. |
| **OVERALL VERDICT** | **PASS** | All requirements fully satisfied with complete audit trail. |
