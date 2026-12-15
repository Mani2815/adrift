from pathlib import Path
Path("rendered").mkdir(exist_ok=True)
import os
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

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

df = pd.read_csv("evaluation/results/global_shap_importance.csv")
df = df.sort_values(by='Mean Absolute SHAP Value', ascending=True)

fig, ax = plt.subplots(figsize=(6, 4))
bars = ax.barh(df['Feature'], df['Mean Absolute SHAP Value'], color='#9467bd')
ax.set_xlabel('Mean |SHAP| Value')
ax.set_title('Global mean absolute SHAP attribution\nover 200 sampled PPO states')

for bar in bars:
    width = bar.get_width()
    ax.text(width + 0.02, bar.get_y() + bar.get_height()/2, f'{width:.2f}', ha='left', va='center')

fig.tight_layout()
os.makedirs("rendered", exist_ok=True)
fig.savefig("rendered/global_shap.png")
