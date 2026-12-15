import pandas as pd
import numpy as np
from scipy import stats

df = pd.read_csv('evaluation/results/legacy/phase2b1_real_latency/raw_results.csv')

print("Total rows:", len(df))
print("\nStats:")
for col in ['decision_latency_seconds', 'action_execution_latency_seconds', 'end_to_end_recovery_seconds']:
    print(f"\n--- {col} ---")
    print(f"Min: {df[col].min()}")
    print(f"Max: {df[col].max()}")
    print(f"Mean: {df[col].mean()}")
    print(f"Median: {df[col].median()}")
    print(f"Std: {df[col].std()}")
    print(f"Zero count: (x == 0) {(df[col] == 0).sum()}")
    print(f"Negative count: (x < 0) {(df[col] < 0).sum()}")

print("\nValidation e2e >= decision:", (df['end_to_end_recovery_seconds'] >= df['decision_latency_seconds']).all())

diff = df['end_to_end_recovery_seconds'] - (df['decision_latency_seconds'] + df['action_execution_latency_seconds'])
print("\ne2e - (decision + action):")
print("Min diff:", diff.min())
print("Max diff:", diff.max())

print("\nAction delays (mean) by action:")
print(df.groupby('action')['action_execution_latency_seconds'].mean())

print("\nExperimental design:")
print("Scenarios:", df['scenario'].nunique(), df['scenario'].unique())
print("Engines:", df['engine'].nunique(), df['engine'].unique())
print("Seeds:", df['seed'].nunique())
print("Trials per seed/scenario/engine:", df.groupby(['engine', 'scenario', 'seed']).size().mean())

rule = df[df['engine'] == 'Baseline Rule Engine']['end_to_end_recovery_seconds'].values
ppo = df[df['engine'] == 'PPO Agent']['end_to_end_recovery_seconds'].values

print("\nStats (Rule E2E):")
print(f"Mean: {rule.mean():.4f}, Median: {np.median(rule):.4f}, Std: {rule.std(ddof=1):.4f}")
print(f"95% CI: {1.96 * rule.std(ddof=1) / np.sqrt(len(rule)):.4f}")

print("\nStats (PPO E2E):")
print(f"Mean: {ppo.mean():.4f}, Median: {np.median(ppo):.4f}, Std: {ppo.std(ddof=1):.4f}")
print(f"95% CI: {1.96 * ppo.std(ddof=1) / np.sqrt(len(ppo)):.4f}")

if len(rule) == len(ppo):
    print("\nPaired t-test:")
    t, p = stats.ttest_rel(rule, ppo)
    print(f"t = {t}, p = {p}")
else:
    print(f"\nLengths don't match for paired t-test: Rule={len(rule)}, PPO={len(ppo)}")
