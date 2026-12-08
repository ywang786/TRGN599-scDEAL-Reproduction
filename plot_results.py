from pathlib import Path
import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

# Load the actual reproduction results
results = pd.read_csv(
    "reproduction_results/benchmark_comparison.csv"
)

published = results.loc[0, "Published_F1"]
reproduced = results.loc[0, "Reproduced_F1"]

# Create the benchmark comparison figure
fig, ax = plt.subplots(figsize=(5, 4))

bars = ax.bar(
    ["Published", "Reproduced"],
    [published, reproduced],
    color=["#94A3B8", "#397C99"],
    width=0.55
)

ax.set_ylabel("Weighted F1-score")
ax.set_ylim(0, 1.08)
ax.set_title(
    "Reproduction of scDEAL on GSE110894\n"
    "I-BET-762 drug response prediction"
)

for bar, value in zip(bars, [published, reproduced]):
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        value + 0.015,
        "{:.4f}".format(value),
        ha="center",
        va="bottom"
    )

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

fig.tight_layout()

output = Path("reproduction_results")

fig.savefig(
    output / "f1_comparison.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close(fig)

print("Figure saved successfully.")
