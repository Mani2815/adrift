from pathlib import Path
Path("rendered").mkdir(exist_ok=True)
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 12,
    "axes.labelsize": 14,
    "axes.titlesize": 15,
    "xtick.labelsize": 11,
    "ytick.labelsize": 11,
    "legend.fontsize": 11,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})

# Rounded legacy comparison_report.csv values
systems = ['Rule Engine', 'PPO Agent']
success = [97.17, 99.29]
uptime = [99.997, 99.981]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.5))

bars1 = ax1.bar(systems, success, color=['#1f77b4', '#ff7f0e'], width=0.6)
ax1.set_ylabel('Simulated Recovery Success Rate (%)')
ax1.set_title('Simulated Recovery Success (Protocol B)')
ax1.set_ylim(95, 100)
for bar in bars1:
    yval = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2, yval + 0.1, f'{yval:.2f}%', ha='center', va='bottom', fontweight='bold')

bars2 = ax2.bar(systems, uptime, color=['#1f77b4', '#ff7f0e'], width=0.6)
ax2.set_ylabel('Pipeline Uptime (%)')
ax2.set_title('Pipeline Uptime (Protocol B)')
ax2.set_ylim(99.95, 100.0)
for bar in bars2:
    yval = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2, yval + 0.002, f'{yval:.3f}%', ha='center', va='bottom', fontweight='bold')

fig.tight_layout()
os.makedirs("rendered", exist_ok=True)
fig.savefig("rendered/rule_vs_ppo_recovery.png")
