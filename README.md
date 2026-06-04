# Gene Expression Prediction from Pathology Images and Spatial Transcriptomics

This repository contains code and analysis for our undergraduate research project on predicting spatial gene expression at near-single-cell resolution by integrating H&E histology images with spatial transcriptomics data.

Our work is built upon **iStar** ([Zhang et al., *Nature Biotechnology* 2024](https://doi.org/10.1038/s41587-023-02019-9)) and extends it to new datasets including 10x Genomics Visium human breast cancer tissue and Xenium mouse brain whole-section data.

---

## Overview

Spatial transcriptomics platforms such as 10x Visium capture gene expression at the spot level (~55 µm diameter), which is coarser than individual cells. iStar uses a hierarchical vision transformer trained on H&E images to predict gene expression at super-resolution (near-single-cell level, ~8 µm).

This project applies and evaluates the iStar pipeline on:
- **10x Visium** — Human breast cancer (FFPE)
- **Xenium** — Mouse brain whole section (FFPE)

We also contribute three utility scripts for Xenium image preprocessing and quantitative evaluation of prediction quality.

---

## Repository Structure

```
.
├── README.md
├── LICENSE
├── requirements.txt
│
├── # ── Core iStar scripts ──────────────────────────────────────
├── preprocess.py           # Pad histology image to 256-px multiples
├── rescale.py              # Rescale image / coordinates to target pixel size
├── extract_features.py     # Extract patch embeddings via HIPT
├── get_mask.py             # Auto-detect tissue mask from embeddings
├── select_genes.py         # Select top-N most variable genes
├── train.py                # Train the gene expression prediction model
├── impute.py               # Predict super-resolution gene expression
├── impute_by_basic.py      # Basic imputation utilities
├── aggregate_imputed.py    # Aggregate predictions to spot level
├── reorganize_imputed.py   # Reorganize imputed output files
├── cluster.py              # Cluster pixels by gene / histology embeddings
├── differential.py         # Differential expression between clusters
├── enrich.py               # Gene set enrichment analysis
├── marker_score.py         # Score pixels by marker gene signatures
├── pixannot.py             # Pixel-level cell type annotation
├── plot_imputed.py         # Visualize imputed gene expression maps
├── plot_spots.py           # Visualize spot-level expression
├── visual.py               # Core visualization utilities
├── connected_components.py # Spatial connected-component filtering
├── reduce_dim.py           # Dimensionality reduction utilities
├── structural_similarity.py# SSIM-based evaluation helpers
├── image.py                # Image crop / upscale utilities
├── utils.py                # General I/O utilities
├── hipt_4k.py              # HIPT 4k-patch model
├── hipt_model_utils.py     # HIPT model loading helpers
├── hipt_heatmap_utils.py   # HIPT attention heatmap tools
├── vision_transformer.py   # ViT-256 backbone
├── vision_transformer4k.py # ViT-4k backbone
│
├── # ── Shell workflow scripts ──────────────────────────────────
├── run.sh                  # Full pipeline (edit prefix / device inside)
├── run_demo.sh             # Quick demo run on data/demo/
├── download_checkpoints.sh # Download pretrained HIPT weights
├── download_demo.sh        # Download demo dataset
│
├── custom/                 # Scripts added by this project
│   ├── image_structure.py  # Xenium OME-TIFF → RGB PNG preprocessing
│   ├── exchange.py         # Merge per-gene pickle files into a TSV matrix
│   └── get_corr.py         # Evaluate predictions vs. ground-truth counts
│
└── data/
    └── demo/               # Minimal demo dataset (Visium human breast cancer)
        ├── cnts.tsv            # Gene count matrix (spots × genes)
        ├── locs-raw.tsv        # Spot pixel coordinates
        ├── he-raw.jpg          # H&E histology image
        ├── pixel-size-raw.txt  # Native pixel size in µm
        └── radius-raw.txt      # Spot radius in pixels
```

---

## Requirements

```
Python >= 3.9
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Key packages: PyTorch 2.0, PyTorch Lightning, scikit-image, einops, UMAP, seaborn.

---

## Quick Start (Demo)

### 1. Download pretrained checkpoints

```bash
bash download_checkpoints.sh
# Places vit256_small_dino.pth and vit4k_xs_dino.pth into checkpoints/
```

> Model weights are not included in this repository due to file size.  
> They are originally from [HIPT](https://github.com/mahmoodlab/HIPT).

### 2. Run the demo

```bash
bash run_demo.sh
```

This runs the full pipeline on the small demo dataset in `data/demo/` and writes results into that directory.

### 3. Run on your own data

Prepare a data folder with:

| File | Description |
|---|---|
| `he-raw.jpg` | Raw H&E histology image |
| `cnts.tsv` | Spot × gene count matrix (spot ID as first column) |
| `locs-raw.tsv` | Spot pixel coordinates (spot ID, x, y) |
| `pixel-size-raw.txt` | Native pixel size in µm (e.g. `0.5`) |
| `radius-raw.txt` | Spot radius in pixels |

Edit `run.sh` to set `prefix`, `device`, and `n_genes`, then:

```bash
bash run.sh
```

---

## Xenium Preprocessing (custom)

Xenium FFPE data ships as OME-TIFF files with sub-micron resolution. Use `custom/image_structure.py` to rescale and convert before running iStar:

```bash
python custom/image_structure.py morphology.ome.tif he-raw.jpg
```

This rescales from the native resolution to 0.5 µm/pixel and pads to multiples of 256 pixels.

---

## Evaluating Predictions (custom)

After running `impute.py`, per-gene predictions are stored as pickle files in `cnts-super/`.

**Merge all predictions into one TSV:**
```bash
python custom/exchange.py data/demo/cnts-super merged.tsv
```

**Compute evaluation metrics (MSE, RMSE, MAE, R², Pearson) per gene:**
```bash
python custom/get_corr.py data/demo/cnts.tsv data/demo/cnts-super gene_metrics.tsv predicted_aligned.tsv
```

---

## Datasets

| Dataset | Platform | Tissue | Source |
|---|---|---|---|
| Human Breast Cancer | 10x Visium FFPE | Breast (IDC) | [10x Genomics](https://www.10xgenomics.com/datasets/human-breast-cancer-ductal-carcinoma-in-situ-invasive-carcinoma-ffpe-1-standard-1-3-0) |
| Mouse Brain Whole Section | 10x Xenium | Mouse brain | [10x Genomics](https://www.10xgenomics.com/datasets/xenium-ffpe-mouse-brain-whole-section) |

Raw data files are not included due to size. Download from the links above and place them in `data/`.

---

## Acknowledgements

This project is based on:

- **iStar**: Zhang et al., *Inferring super-resolution tissue architecture by integrating spatial transcriptomics with histology*, Nature Biotechnology (2024). [DOI](https://doi.org/10.1038/s41587-023-02019-9)
- **HIPT**: Chen et al., *Scaling Vision Transformers to Gigapixel Images via Hierarchical Self-Supervised Learning*, CVPR (2022). [GitHub](https://github.com/mahmoodlab/HIPT)
- **DINO**: Caron et al., *Emerging Properties in Self-Supervised Vision Transformers*, ICCV (2021). [GitHub](https://github.com/facebookresearch/dino)

---

## License

The iStar codebase is licensed under GPL-3.0. See [LICENSE](LICENSE).  
Custom scripts in `custom/` are released under the same license.
