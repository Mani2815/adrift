#!/usr/bin/env python3
"""
Regenerate MTTR comparison figure from fresh experiment data.
Handles near-zero computational MTTR by using annotations instead of invisible bars.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))

import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

# IEEE-quality settings
plt.rcParams.update({
    "font.family": "serif",
    "font.size": 11,
    "axes.labelsize": 13,
    "axes.titlesize": 14,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 10,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
csv_path = os.path.join(BASE, 'evaluation', 'results', 'results.csv')
fig_dir_eval = os.path.join(BASE, 'rendered')
os.makedirs(fig_dir_eval, exist_ok=True)

df = pd.read_csv(csv_path)
agg = df.groupby(['scenario', 'system_type']).agg(
    mttr_mean=('mttr', 'mean'),
    success_mean=('success_rate', 'mean'),
).reset_index()

scenarios = sorted(agg['scenario'].unique())
bl = agg[agg['system_type'] == 'Baseline Rule Engine'].set_index('scenario')
pp = agg[agg['system_type'] == 'PPO Agent'].set_index('scenario')

bv = [bl.loc[s, 'mttr_mean'] if s in bl.index else 0 for s in scenarios]
pv = [pp.loc[s, 'mttr_mean'] if s in pp.index else 0 for s in scenarios]

# Check if ALL values are effectively zero
all_zero = all(v == 0.0 for v in bv + pv)

fig, ax = plt.subplots(figsize=(10, 5.5))

x = np.arange(len(scenarios))
bar_w = 0.35

if all_zero:
    # ALL MTTR values are zero — use annotation-based visualization
    # Draw a baseline at zero and annotate each position

    # Light reference bars at a tiny height just for visual presence
    ax.bar(x - bar_w/2, [0]*len(x), bar_w, label='Baseline Rule Engine', color='#1f77b4', alpha=0.7)
    ax.bar(x + bar_w/2, [0]*len(x), bar_w, label='PPO Agent', color='#ff7f0e', alpha=0.7)

    # Add marker symbols at each position
    for i in x:
        ax.plot(i - bar_w/2, 0, 's', color='#1f77b4', markersize=8, zorder=5)
        ax.plot(i + bar_w/2, 0, 's', color='#ff7f0e', markersize=8, zorder=5)

    # Add a prominent annotation band
    ax.axhline(y=0, color='gray', linewidth=0.8, linestyle='-', alpha=0.5)

    # Annotate with actual values
    for i, s in enumerate(scenarios):
        b_val = bv[i]
        p_val = pv[i]
        ax.annotate(f'0.00 s', xy=(i - bar_w/2, 0), xytext=(i - bar_w/2, 0.015),
                    ha='center', va='bottom', fontsize=7.5, color='#1f77b4', fontweight='bold')
        ax.annotate(f'0.00 s', xy=(i + bar_w/2, 0), xytext=(i + bar_w/2, -0.015),
                    ha='center', va='top', fontsize=7.5, color='#ff7f0e', fontweight='bold')

    # Set Y-axis to show a meaningful but small range centred on zero
    ax.set_ylim(-0.05, 0.05)
    ax.set_yticks([-0.04, -0.02, 0.00, 0.02, 0.04])

    # Add explanatory text box
    textbox = (
        "All MTTR values = 0.00 s\n"
        "Measures computational decision overhead only.\n"
        "Operational sleep delays bypassed in simulation."
    )
    props = dict(boxstyle='round,pad=0.5', facecolor='lightyellow', edgecolor='gray', alpha=0.9)
    ax.text(0.98, 0.95, textbox, transform=ax.transAxes, fontsize=8.5,
            verticalalignment='top', horizontalalignment='right', bbox=props)

else:
    # Normal case — some MTTR values are non-zero
    ax.bar(x - bar_w/2, bv, bar_w, label='Baseline Rule Engine', color='#1f77b4')
    ax.bar(x + bar_w/2, pv, bar_w, label='PPO Agent', color='#ff7f0e')

    for i in range(len(x)):
        ax.text(i - bar_w/2, bv[i], f'{bv[i]:.4f}', ha='center', va='bottom', fontsize=7)
        ax.text(i + bar_w/2, pv[i], f'{pv[i]:.4f}', ha='center', va='bottom', fontsize=7)

ax.set_ylabel('Computational MTTR (seconds)')
ax.set_title('Computational MTTR by Scenario')
ax.set_xticks(list(x))
ax.set_xticklabels(scenarios, rotation=35, ha='right')
ax.legend(framealpha=0.9, loc='upper left')
ax.grid(axis='y', alpha=0.2)
fig.tight_layout()

out_eval = os.path.join(fig_dir_eval, 'mttr_comparison.png')
fig.savefig(out_eval, dpi=300)
plt.close(fig)

print(f"✅ MTTR figure saved to {out_eval}")
