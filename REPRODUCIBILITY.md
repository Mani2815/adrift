# Reproducing ADRIFT results

## Verify the paired result without retraining

Use a clean checkout. The audit used Python 3.9 with NumPy 1.26.4, pandas 2.2.0, SciPy 1.13.1, Matplotlib 3.9.4, seaborn 0.13.2 and pytest 8.4.2. The requirements file contains both pinned versions and ranges.

```sh
python -m pip install -r requirements.txt
shasum -a 256 -c docs/RESEARCH_SHA256SUMS
python -m pytest -q tests/test_archived_crn.py
python -m pytest -q -k 'not TestDockerIntegration'
```

The first test matches scenario and evaluation seed, checks event-stream fingerprints and recomputes the success rates and two-sided signed-rank test for run `20261012T230042Z`. An injected fault without a recovery trigger scores zero under the accepted paper's definition. All 140 archived trials have triggers. The [October manifest](docs/CAMERA_READY_RELEASE_MANIFEST.json) preserves the earlier definition and historical digests. Use the [audit](ADRIFT_REPOSITORY_AUDIT.md) for discrepancies.

The optional manuscript preservation test uses the private historical `main.tex` in the parent directory or the path supplied in `ADRIFT_MANUSCRIPT`. The public [author manuscript](paper/) is a later revision. Run Docker integration tests only on a disposable stack because they restart the consumer.

## Rebuild figures and explore earlier experiments

From the repository root, run the scripts below. They write to the ignored `rendered/` directory.

```sh
for script in evaluation/figure_scripts/*.py; do python "$script"; done
python evaluation/legacy_analysis/regen_mttr_figure.py
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python evaluation/legacy_analysis/run_mttr_rerun.py
```

The cross-seed plot reads the four highest-ranked features. Other plots cover historical comparisons, sensitivity, temporal segments and global SHAP. The temporal script reads the archived CSV, including its 96% late segment. Draft plots and rounded rule/PPO comparisons describe earlier experiments. The legacy MTTR rerun uses a separate directory per run because the old logger truncates its output. It disables simulated sleep and measures computation, so use the Docker data for operational timing.

Historical reports preserve earlier paths and assumptions. Interpret `ADRIFT/` as the repository root and consult [legacy results](evaluation/results/legacy/) for relocated runs. The [compressed runtime files](evaluation/results/legacy/runtime/) span multiple sessions. Decompress with `gzip -dc` or read CSVs directly with pandas. Three logs omit machine-specific path prefixes. Draft figure folders distinguish source collections and imply no chronological ordering.

## Original pipeline workflow

Use a disposable checkout for the older commands below. Some write over tracked artifacts. Raw datasets and local service credentials must be supplied separately. The [dataset checksums](docs/DATASET_SHA256SUMS) identify 11 local raw and processed files. Run `shasum -a 256 -c docs/DATASET_SHA256SUMS` only after obtaining the inputs and preparing the corresponding files.

## Hardware Specifications
- **Operating System**: macOS
- **CPU**: (Standard Evaluation Hardware)

## Software Versions & Dependencies
- **Python**: 3.9+
- See `requirements.txt` for package requirements, including:
  - `stable-baselines3`
  - `river`
  - `pandas`
  - `matplotlib`
  - `seaborn`

## Configuration & Seeds
Earlier simulations could draw recovery randomness from global state. Use the paired CRN run above for the primary comparison.
- **Global Seed**: `42`
- **Trial Seeds**: Increment by 1 per trial (e.g., `np.random.seed(trial)`)

## Execution Order & Commands

To recreate the full evaluation from scratch, execute the following commands in the root of the repository (`/ADRIFT`):

1. **Train the PPO Agent and Export Hyperparameters**
   ```bash
   python ppo/train_ppo.py
   ```
   *Expected Output*: Saved model checkpoint in `models/ppo_agent.zip`, learning curve in `logs/ppo_learning_curve.csv`, and configurations in `ppo/ppo_configuration.json` and `.tex`.

2. **Run Chronological Dataset Evaluation**
   ```bash
   python evaluation/dataset_runner.py
   ```
   *Expected Output*: `evaluation/results/dataset_drifts.csv` and `dataset_throughput.csv`.

3. **Run Multi-Scenario Experiment Simulator**
   ```bash
   python evaluation/experiment_runner.py
   ```
   *Expected Output*: `evaluation/results/results.csv` tracking MTTR, Success Rate, and Uptime across scenarios.

4. **Run Detector Ablation**
   ```bash
   python evaluation/detector_ablation.py
   ```
   *Expected Output*: `evaluation/results/detector_ablation.csv` and corresponding plots assessing the performance of ADWIN, DDM, KSWIN, and the fused ensemble.

5. **Run Recovery Action Analysis**
   ```bash
   python evaluation/recovery_analysis.py
   ```
   *Expected Output*: `evaluation/results/recovery_analysis.csv` distinguishing between `Observed` and `Simulated` metrics.

6. **Generate Multi-Seed Statistics**
   ```bash
   python evaluation/multi_seed_evaluator.py
   ```
   *Expected Output*: `evaluation/results/multi_seed_stats.csv`

7. **Generate Tables and Figures**
   ```bash
   python evaluation/generate_tables.py
   python evaluation/generate_publication_figures.py
   python evaluation/regen_ieee_figures.py
   ```
   *Expected Output*: All LaTeX tables (`.tex`) and high-resolution figures (`.png`, `.pdf`, `.svg`) placed in `evaluation/results/ieee_figures/` and synced with the manuscript directory.
