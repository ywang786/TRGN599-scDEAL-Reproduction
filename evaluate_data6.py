from pathlib import Path
import pandas as pd
import scanpy as sc
import numpy as np
from sklearn.metrics import (
    f1_score,
    classification_report,
    confusion_matrix,
    accuracy_score
)

# Locate the generated prediction file
files = list(Path("save/adata").glob("GSE110894*.h5ad"))
if not files:
    raise FileNotFoundError("Prediction file not found.")

path = max(files, key=lambda p: p.stat().st_mtime)
adata = sc.read_h5ad(str(path))

# Extract ground-truth and predicted labels
y_true = adata.obs["sensitive"].astype(int)
y_pred = adata.obs["sens_label"].astype(int)

assert len(y_true) == len(y_pred)
assert set(y_true.unique()) == {0, 1}
assert set(y_pred.unique()).issubset({0, 1})

# Calculate the same metric used by the authors
published_f1 = 0.968
reproduced_f1 = f1_score(
    y_true, y_pred, average="weighted"
)

# Verify against the original script output
score_file = Path(
    "save/bulk_fGSE110894_f1_score_ori.txt"
)
original_score = float(
    score_file.read_text().strip().splitlines()[-1].split()[-1]
)

assert np.isclose(
    original_score, reproduced_f1,
    rtol=0, atol=1e-10
)

output = Path("reproduction_results")
output.mkdir(exist_ok=True)

# Save benchmark comparison
summary = pd.DataFrame([{
    "Dataset": "GSE110894",
    "Drug": "I-BET-762",
    "Cells": adata.n_obs,
    "Genes": adata.n_vars,
    "Published_F1": published_f1,
    "Reproduced_F1": reproduced_f1,
    "Difference": reproduced_f1 - published_f1,
    "Accuracy": accuracy_score(y_true, y_pred)
}])

summary.to_csv(
    output / "benchmark_comparison.csv",
    index=False
)

# Save individual cell predictions
predictions = adata.obs[
    ["sensitive", "sens_label", "sens_preds"]
].copy()

predictions.columns = [
    "Ground_truth",
    "Predicted_label",
    "Sensitivity_probability"
]

predictions.to_csv(output / "cell_predictions.csv")

# Save confusion matrix
matrix = pd.DataFrame(
    confusion_matrix(y_true, y_pred, labels=[0, 1]),
    index=["Actual_Resistant", "Actual_Sensitive"],
    columns=["Predicted_Resistant", "Predicted_Sensitive"]
)

matrix.to_csv(output / "confusion_matrix.csv")

# Save classification report
report = classification_report(
    y_true,
    y_pred,
    labels=[0, 1],
    target_names=["Resistant", "Sensitive"],
    output_dict=True
)

pd.DataFrame(report).transpose().to_csv(
    output / "classification_report.csv"
)

print(summary.to_string(index=False))
print("\nOriginal score:", original_score)
print("Independent verification passed.")
print("All reproduction results saved successfully.")
