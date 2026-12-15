from pathlib import Path
Path("rendered").mkdir(exist_ok=True)
import matplotlib.pyplot as plt
import numpy as np

# Set publication style
plt.rcParams.update({
    "font.size": 8,
    "axes.labelsize": 8,
    "xtick.labelsize": 7.5,
    "ytick.labelsize": 8,
    "font.family": "sans-serif",
    "figure.dpi": 300,
    "lines.linewidth": 1.0,
})

import pandas as pd
table = pd.read_csv("evaluation/results/camera_ready_phase3_shap/cross_seed_stability.csv").nsmallest(4, "overall_rank")
features = table.feature.tolist()
means = table.mean_importance.tolist()
stds = table.std_importance.tolist()

# Invert for top-down display (rank 1 at top)
y_pos = np.arange(len(features))[::-1]

fig, ax = plt.subplots(figsize=(3.35, 1.45))

bars = ax.barh(
    y_pos,
    means,
    xerr=stds,
    color="#2b5c8f",
    ecolor="#d95f02",
    capsize=3,
    height=0.55,
    alpha=0.9,
    edgecolor="black",
    linewidth=0.6,
    error_kw={"elinewidth": 0.8, "capthick": 0.8}
)

ax.set_yticks(y_pos)
ax.set_yticklabels(features)
ax.set_xlabel("Cross-Seed Mean |SHAP| (Action Probability)")
ax.set_xlim(0, 0.098)
ax.set_xticks([0.00, 0.02, 0.04, 0.06, 0.08])
ax.grid(axis="x", linestyle="--", alpha=0.5, linewidth=0.5)

# Value annotations inside or beside bars
for i, (m, s, y) in enumerate(zip(means, stds, y_pos)):
    ax.text(m + s + 0.002, y, f"{m:.3f}", va="center", ha="left", fontsize=6.8, color="#2d3436", fontweight="medium")

plt.subplots_adjust(left=0.28, right=0.95, top=0.92, bottom=0.25)

out_pdf = "rendered/fig_shap_cross_seed.pdf"
out_png = "rendered/fig_shap_cross_seed.png"
fig.savefig(out_pdf, bbox_inches="tight")
fig.savefig(out_png, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Successfully generated clean SHAP figures:", out_pdf, out_png)
