#!/usr/bin/env python3
"""
ADRIFT Fresh MTTR Experiment Rerun
Runs the complete 140-trial evaluation from scratch and saves results separately.
Does NOT modify any experimental parameters — uses the existing codebase as-is.
"""
import sys
import os
import json
import shutil
import time
from datetime import datetime, timezone

os.environ["MPLBACKEND"] = "Agg"

# The legacy logger truncates results.csv. Run against a fresh copy.
import tempfile
from pathlib import Path
source = Path(__file__).resolve().parents[2]
rendered = source / "rendered"
rendered.mkdir(exist_ok=True)
run = Path(tempfile.mkdtemp(prefix="mttr-", dir=rendered))
print("Isolated legacy workspace", run)
for folder in ("config", "consumer", "producer", "recovery", "evaluation",
               "data", "ppo", "explainability", "monitoring", "models"):
    for path in (source / folder).rglob("*"):
        if "results" in path.parts or path.is_symlink():
            continue
        if path.suffix == ".py" or path == source / "models/ppo_agent.zip":
            target = run / path.relative_to(source)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
ADRIFT_ROOT = str(run)
sys.path.insert(0, ADRIFT_ROOT)

# Capture configuration BEFORE running
config_snapshot = {
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "python_version": sys.version,
    "experiment": "MTTR Evaluation Rerun",
    "scenarios": [
        "Sudden Drift", "Gradual Drift", "Incremental Drift", "Recurring Drift",
        "Consumer Crash", "High Latency", "Data Processing Failure"
    ],
    "systems": ["Baseline Rule Engine", "PPO Agent"],
    "trials_per_scenario_per_system": 10,
    "total_trials": 140,
    "events_per_trial": 250,
    "seeds": list(range(10)),
    "time_sleep_monkeypatched": True,
    "mttr_measurement": "computational_overhead_only",
    "notes": "time.sleep is monkeypatched to no-op in experiment_runner.py line 8. "
             "MTTR therefore measures only Python function call overhead (microseconds), "
             "NOT simulated operational recovery time."
}

# Create output directory
output_dir = os.path.join(ADRIFT_ROOT, "evaluation", "results", "final_rerun_mttr")
os.makedirs(output_dir, exist_ok=True)

# Save config
with open(os.path.join(output_dir, "config.json"), "w") as f:
    json.dump(config_snapshot, f, indent=2)
print(f"✅ Config saved to {output_dir}/config.json")

# Get SB3 version
try:
    import stable_baselines3
    config_snapshot["sb3_version"] = stable_baselines3.__version__
except ImportError:
    config_snapshot["sb3_version"] = "not installed"

# Now run the actual experiment
print("\n" + "=" * 60)
print("RUNNING FRESH MTTR EXPERIMENT (140 TRIALS)")
print("=" * 60 + "\n")

# We run experiment_runner's logic directly
os.chdir(ADRIFT_ROOT)

# Import and run
import importlib.util
spec = importlib.util.spec_from_file_location("experiment_runner",
    os.path.join(ADRIFT_ROOT, "evaluation", "experiment_runner.py"))
module = importlib.util.module_from_spec(spec)

start_wall = time.time()
spec.loader.exec_module(module)
module.run_experiments()
end_wall = time.time()

print(f"\n⏱️ Total wall-clock time: {end_wall - start_wall:.2f}s")

# Copy fresh results
results_csv = os.path.join(ADRIFT_ROOT, "evaluation", "results", "results.csv")
if os.path.exists(results_csv):
    shutil.copy2(results_csv, os.path.join(output_dir, "raw_results.csv"))
    print(f"✅ Raw results saved to {output_dir}/raw_results.csv")

# Generate aggregated results with AS LOGGED MTTR
import pandas as pd
import numpy as np

df = pd.read_csv(results_csv)

# Per-scenario aggregation
agg = df.groupby(['scenario', 'system_type']).agg(
    mttr_mean=('mttr', 'mean'),
    mttr_std=('mttr', 'std'),
    mttr_min=('mttr', 'min'),
    mttr_max=('mttr', 'max'),
    success_mean=('success_rate', 'mean'),
    success_std=('success_rate', 'std'),
    uptime_mean=('uptime', 'mean'),
    uptime_std=('uptime', 'std'),
    n_trials=('mttr', 'count')
).reset_index()

agg.to_csv(os.path.join(output_dir, "aggregated_results.csv"), index=False)
print(f"✅ Aggregated results saved to {output_dir}/aggregated_results.csv")

# Print detailed table
print("\n" + "=" * 120)
print("FRESH MTTR EXPERIMENT RESULTS — AS LOGGED VALUES")
print("=" * 120)
print(f"{'Scenario':<30} {'System':<25} {'MTTR Mean':>12} {'MTTR Std':>12} {'MTTR Min':>12} {'MTTR Max':>12} {'Success%':>10} {'Uptime%':>10}")
print("-" * 120)
for _, row in agg.iterrows():
    print(f"{row['scenario']:<30} {row['system_type']:<25} {row['mttr_mean']:>12.8f} {row['mttr_std']:>12.8f} {row['mttr_min']:>12.8f} {row['mttr_max']:>12.8f} {row['success_mean']:>10.2f} {row['uptime_mean']:>10.4f}")

# Overall summary
print("\n" + "=" * 60)
print("OVERALL AGGREGATES")
print("=" * 60)
for sys_type in ['Baseline Rule Engine', 'PPO Agent']:
    subset = agg[agg['system_type'] == sys_type]
    overall_mttr = subset['mttr_mean'].mean()
    overall_success = subset['success_mean'].mean()
    overall_uptime = subset['uptime_mean'].mean()
    print(f"\n{sys_type}:")
    print(f"  Mean MTTR (as logged): {overall_mttr:.10f} s")
    print(f"  Displayed MTTR (2dp):  {overall_mttr:.2f} s")
    print(f"  Mean Success Rate:     {overall_success:.2f}%")
    print(f"  Mean Uptime:           {overall_uptime:.4f}%")

# Also save the overall summary
summary = {
    "rerun_timestamp": datetime.now(timezone.utc).isoformat(),
    "wall_clock_seconds": round(end_wall - start_wall, 2),
    "total_trials": len(df),
    "results": {}
}
for sys_type in ['Baseline Rule Engine', 'PPO Agent']:
    subset = df[df['system_type'] == sys_type]
    summary["results"][sys_type] = {
        "mttr_mean_unrounded": float(subset['mttr'].mean()),
        "mttr_mean_displayed": round(float(subset['mttr'].mean()), 2),
        "mttr_std": float(subset['mttr'].std()),
        "mttr_min": float(subset['mttr'].min()),
        "mttr_max": float(subset['mttr'].max()),
        "success_rate_mean": float(subset['success_rate'].mean()),
        "uptime_mean": float(subset['uptime'].mean()),
    }

with open(os.path.join(output_dir, "summary.json"), "w") as f:
    json.dump(summary, f, indent=2)

print(f"\n✅ Summary saved to {output_dir}/summary.json")
print("\n🏁 MTTR Experiment Rerun Complete.")
