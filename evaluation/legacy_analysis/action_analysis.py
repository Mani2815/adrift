import pandas as pd
df = pd.read_csv('evaluation/results/phase2b2_threshold_sensitivity/summary_stats_corrected.csv')
print(df[['sweep_parameter', 'threshold_value', 'retrain_count', 'ignore_count', 'rollback_count']])
