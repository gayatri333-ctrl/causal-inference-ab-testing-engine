import os
import pandas as pd
import matplotlib.pyplot as plt

summary = pd.read_csv("reports/benchmark_summary.csv")
labels = {"naive": "Naive A/B", "psm": "PSM", "ipw": "IPW"}

fig, axes = plt.subplots(1, 2, figsize=(11, 4))
for ax, col, title in [(axes[0], "bias", "Bias vs confounding strength"),
                       (axes[1], "rmse", "RMSE vs confounding strength")]:
    for m, name in labels.items():
        d = summary[summary["method"] == m]
        ax.plot(d["confounding"], d[col], marker="o", label=name)
    ax.set_xlabel("Confounding strength")
    ax.set_ylabel(col.upper() if col == "rmse" else "Bias")
    ax.set_title(title)
    ax.grid(alpha=0.3)
axes[0].axhline(0, color="black", linewidth=0.8)
axes[0].legend()
plt.tight_layout()

os.makedirs("reports/figures", exist_ok=True)
plt.savefig("reports/figures/bias_vs_confounding.png", dpi=150)
print("Saved reports/figures/bias_vs_confounding.png")
