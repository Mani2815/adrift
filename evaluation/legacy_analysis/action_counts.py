import pandas as pd
RAW_CSV = 'evaluation/results/phase2b2_threshold_sensitivity/raw_results_corrected.csv'
raw = pd.read_csv(RAW_CSV)
action_counts = raw.groupby('configuration_id')['action'].value_counts().unstack(fill_value=0)
print(action_counts)
