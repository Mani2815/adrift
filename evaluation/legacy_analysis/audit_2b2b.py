import pandas as pd
import numpy as np

OUTPUT_DIR = 'evaluation/results/phase2b2_threshold_sensitivity'
RAW_CSV = f"{OUTPUT_DIR}/raw_results_corrected.csv"
SUMMARY_CSV = f"{OUTPUT_DIR}/summary_stats_corrected.csv"

raw = pd.read_csv(RAW_CSV)
summary = pd.read_csv(SUMMARY_CSV)

# 1. Configuration Check
configs = summary[['sweep_parameter', 'threshold_value', 'n_trials']].values.tolist()
print(f"Configurations found: {len(configs)}")
print(summary[['sweep_parameter', 'threshold_value']])

# 2. Sample Size Check
print(f"Total raw rows: {len(raw)}")
print(f"Total actionable events: {len(raw)}")
print(f"Successful events: {raw['success'].sum()}")
trials_count = raw['trial_id'].nunique()
print(f"Unique Trial IDs per config: ~ {trials_count}")
# Wait, trial_ids might be identical string names across configs (e.g. 'Sudden Drift_0').
# Let's count properly:
print(f"Total trials in raw data (scenario + seed + config): {len(raw.groupby(['configuration_id', 'scenario', 'seed']))}")

# 3. Baseline reproduction check
def auth_success(df_sub):
    trial_rates = []
    trials_present = df_sub['trial_id'].unique()
    for t_id in trials_present:
        subset = df_sub[df_sub['trial_id'] == t_id]
        sr = subset['success'].mean()
        trial_rates.append(round(sr, 2) * 100)
    missing = 70 - len(trial_rates)
    for _ in range(missing):
        trial_rates.append(100.0)
    return np.mean(trial_rates)

baseline_sudden = raw[(raw['sweep_parameter'] == 'Sudden Sweep') & (raw['threshold_value'] == 70)]
baseline_gradual = raw[(raw['sweep_parameter'] == 'Gradual Sweep') & (raw['threshold_value'] == 50)]
baseline_default = raw[(raw['sweep_parameter'] == 'Default Sweep') & (raw['threshold_value'] == 60)]

print(f"Baseline Sudden 70: {auth_success(baseline_sudden):.2f}%")
print(f"Baseline Gradual 50: {auth_success(baseline_gradual):.2f}%")
print(f"Baseline Default 60: {auth_success(baseline_default):.2f}%")

# 4. Deltas
deltas = []
ranges = []
for idx, row in summary.iterrows():
    c_id = row['configuration_id']
    sr = row['authoritative_trial_success']
    ranges.append(sr)
    if '70' in c_id and 'Sudden' in c_id: continue
    if '50' in c_id and 'Gradual' in c_id: continue
    if '60' in c_id and 'Default' in c_id: continue
    deltas.append(sr - 97.17142857)

print(f"Min Delta: {min(deltas):.2f}")
print(f"Max Delta: {max(deltas):.2f}")
print(f"Max Abs Delta: {max([abs(d) for d in deltas]):.2f}")
print(f"Perturbation Range: {min(ranges):.2f}% - {max(ranges):.2f}%")

# 6. Action/Policy Check
action_counts = raw.groupby('configuration_id')['action'].value_counts().unstack(fill_value=0)
print(action_counts.reindex(columns=['Ignore Event', 'Retrain Model', 'Rollback Previous Model'], fill_value=0))
print(f"Ignore min-max: {action_counts['Ignore Event'].min()} - {action_counts['Ignore Event'].max()}")
