import pandas as pd
import numpy as np

OUTPUT_DIR = 'evaluation/results/phase2b2_threshold_sensitivity'
RAW_CSV_PATH = f"{OUTPUT_DIR}/raw_results.csv"
SUMMARY_PATH = f"{OUTPUT_DIR}/summary_stats.csv"
ORIGINAL_CSV = 'evaluation/results/results.csv'

raw_df = pd.read_csv(RAW_CSV_PATH)
summary_df = pd.read_csv(SUMMARY_PATH)
orig_df = pd.read_csv(ORIGINAL_CSV)

# Original baseline metric
orig_bl = orig_df[orig_df['system_type'] == 'Baseline Rule Engine']
orig_bl_mean = orig_bl['success_rate'].mean()

print("Original Baseline Success:", orig_bl_mean)

# Config Table
print("\nExact 13-Configuration Table:")
configs = []
for idx, row in summary_df.iterrows():
    sweep = row['sweep_parameter']
    val = row['threshold_value']
    # compute trial count from raw
    raw_sub = raw_df[(raw_df['sweep_parameter'] == sweep) & (raw_df['threshold_value'] == val)]
    trials_with_actions = raw_sub['trial_id'].nunique()
    total_actions = len(raw_sub)
    successes = raw_sub['success'].sum()
    event_success = (successes / total_actions) * 100 if total_actions > 0 else 100.0

    # Trial-level success matching the metrics engine (rounding to 2 decimals)
    trial_rates = []
    for trial_id in raw_sub['trial_id'].unique():
        trial_actions = raw_sub[raw_sub['trial_id'] == trial_id]
        sr = trial_actions['success'].mean()
        trial_rates.append(round(sr, 2) * 100)

    # add missing trials (0 actions -> 100% success per metrics.py)
    while len(trial_rates) < 70:
        trial_rates.append(100.0)

    trial_mean = np.mean(trial_rates)

    configs.append({
        'Sweep': sweep,
        'Threshold': val,
        'Trials': 70,
        'Trials With Actions': trials_with_actions,
        'Actionable Events': total_actions,
        'Successful Events': successes,
        'Global Event Success Rate': event_success,
        'Trial-Averaged Success Rate': trial_mean
    })

config_df = pd.DataFrame(configs)
print(config_df.to_string(index=False))

# Identify max/min deviations
baseline_global = config_df[(config_df['Sweep'] == 'Sudden Sweep') & (config_df['Threshold'] == 70)]['Global Event Success Rate'].values[0]
baseline_trial = config_df[(config_df['Sweep'] == 'Sudden Sweep') & (config_df['Threshold'] == 70)]['Trial-Averaged Success Rate'].values[0]

print("\nBaseline Event-Level:", baseline_global)
print("Baseline Trial-Level (Rounded):", baseline_trial)

config_df['Diff_from_Trial_Baseline'] = config_df['Trial-Averaged Success Rate'] - baseline_trial
config_df['Diff_from_Original_Baseline'] = config_df['Trial-Averaged Success Rate'] - orig_bl_mean

print("\nDeviations from Baseline (Trial-Level):")
print(config_df[['Sweep', 'Threshold', 'Diff_from_Trial_Baseline', 'Diff_from_Original_Baseline']])
