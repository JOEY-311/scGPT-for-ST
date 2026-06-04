"""
Evaluate iStar gene expression predictions against ground-truth spot counts.

Computes MSE, RMSE, MAE, R², and Pearson correlation per gene between
the original spot-level counts (cnts.tsv) and the iStar super-resolution
predictions (cnts-super/*.pickle), aggregated back to spot level.

Usage:
    python get_corr.py <cnts.tsv> <cnts-super-folder> <metrics_out.tsv> <pred_out.tsv>
"""

import sys
import os
import pickle
import glob
import numpy as np
import pandas as pd
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
from scipy.stats import pearsonr


def main():
    cnts_path      = sys.argv[1] if len(sys.argv) > 1 else "data/demo/cnts.tsv"
    pickle_folder  = sys.argv[2] if len(sys.argv) > 2 else "cnts-super"
    output_metrics = sys.argv[3] if len(sys.argv) > 3 else "gene_metrics.tsv"
    output_pred    = sys.argv[4] if len(sys.argv) > 4 else "predicted_aligned.tsv"

    df_true = pd.read_csv(cnts_path, sep="\t", index_col=0)

    pred_dict = {}
    for pf in sorted(glob.glob(os.path.join(pickle_folder, "*.pickle"))):
        gene = os.path.basename(pf).replace(".pickle", "")
        with open(pf, "rb") as f:
            data = pickle.load(f)
        arr = np.array(data).squeeze()
        if len(arr) != df_true.shape[0]:
            print(f"Warning: {gene} length mismatch, skipping")
            continue
        pred_dict[gene] = arr

    df_pred = pd.DataFrame(pred_dict, index=df_true.index)

    common_genes = df_true.columns.intersection(df_pred.columns)
    df_true = df_true[common_genes]
    df_pred = df_pred[common_genes]

    results = []
    for gene in common_genes:
        y_true = df_true[gene].values
        y_pred = df_pred[gene].values
        mse  = mean_squared_error(y_true, y_pred)
        rmse = np.sqrt(mse)
        mae  = mean_absolute_error(y_true, y_pred)
        r2   = r2_score(y_true, y_pred)
        if np.std(y_pred) == 0 or np.std(y_true) == 0:
            corr = np.nan
        else:
            corr, _ = pearsonr(y_true, y_pred)
        results.append([gene, mse, rmse, mae, r2, corr])

    metrics_df = pd.DataFrame(results, columns=["Gene", "MSE", "RMSE", "MAE", "R2", "Pearson"])
    metrics_df.to_csv(output_metrics, sep="\t", index=False)
    df_pred.to_csv(output_pred, sep="\t")

    print(f"Evaluated {len(common_genes)} genes.")
    print(f"Metrics → {output_metrics}")
    print(f"Predictions → {output_pred}")


if __name__ == "__main__":
    main()
