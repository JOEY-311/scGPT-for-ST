"""
Merge per-gene iStar prediction pickle files into a single TSV matrix.

Each .pickle file in the input folder corresponds to one gene and contains
the super-resolution expression array for that gene. This script stacks
them into a (genes × pixels) matrix and writes a tab-separated file.

Usage:
    python exchange.py <cnts-super-folder> <output.tsv>
"""

import os
import sys
import pickle
import numpy as np
import pandas as pd


def main():
    input_folder = sys.argv[1] if len(sys.argv) > 1 else "cnts-super"
    output_file = sys.argv[2] if len(sys.argv) > 2 else "merged.tsv"

    data_list = []
    index_list = []

    for filename in sorted(os.listdir(input_folder)):
        if not filename.endswith(".pickle"):
            continue
        file_path = os.path.join(input_folder, filename)
        with open(file_path, "rb") as f:
            content = pickle.load(f)
        if isinstance(content, np.ndarray):
            content = content.flatten()
        data_list.append(content)
        index_list.append(filename.replace(".pickle", ""))

    df = pd.DataFrame(data_list, index=index_list)
    df.to_csv(output_file, sep="\t", index=True)
    print(f"Saved {len(data_list)} genes × {df.shape[1]} pixels → {output_file}")


if __name__ == "__main__":
    main()
