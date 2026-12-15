from pathlib import Path
Path("rendered").mkdir(exist_ok=True)
import os
import matplotlib
matplotlib.use('Agg')
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

df = pd.read_csv("evaluation/results/temporal_robustness.csv")
plt.figure(figsize=(10, 5))
sns.lineplot(data=df, x="Segment", y="Success Rate", marker="o", label="Simulated Recovery Success Rate (%)")
sns.lineplot(data=df, x="Segment", y="Uptime", marker="s", label="Uptime (%)")
plt.title("Temporal Consistency Across Stream Segments")
plt.xlabel("Predeclared temporal consistency segments")
plt.ylim(0, 110)
plt.grid(True)

out_dir = "rendered"
os.makedirs(out_dir, exist_ok=True)
plt.savefig(os.path.join(out_dir, "temporal_robustness.png"), dpi=300)
plt.close()
