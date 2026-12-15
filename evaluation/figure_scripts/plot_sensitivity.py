from pathlib import Path
Path("rendered").mkdir(exist_ok=True)
import os
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 10,
    "axes.labelsize": 12,
    "axes.titlesize": 13,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 10,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})

df = pd.read_csv("evaluation/results/phase2b2_threshold_sensitivity/summary_stats_corrected.csv")

fig, axes = plt.subplots(1, 3, figsize=(12, 4), sharey=True)

# Define sweeps
sweeps = ['Sudden Sweep', 'Gradual Sweep', 'Default Sweep']
titles = ['A) Sudden Threshold Sweep', 'B) Gradual Threshold Sweep', 'C) Default Threshold Sweep']

for i, (sweep, title) in enumerate(zip(sweeps, titles)):
    sub = df[df['sweep_parameter'] == sweep].sort_values(by='threshold_value')
    axes[i].plot(sub['threshold_value'], sub['authoritative_trial_success'], marker='o', color='#1f77b4')
    axes[i].set_title(title)
    axes[i].set_xlabel('Threshold Value')
    if i == 0:
        axes[i].set_ylabel('Recovery Success Rate (%)')
    axes[i].axhline(y=97.17, color='r', linestyle='--', label='Baseline (97.17%)')
    axes[i].grid(True, alpha=0.3)
    if i == 0:
        axes[i].legend(loc='lower left')

fig.tight_layout()
os.makedirs("rendered", exist_ok=True)
fig.savefig("rendered/baseline_sensitivity_3panel.png")
