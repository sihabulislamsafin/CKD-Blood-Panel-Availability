# Chronic Kidney Disease Classification Under Simulated Loss of Four Hematological Measurements

[![DOI](https://zenodo.org/badge/github/1473891747.svg)](https://doi.org/10.5281/zenodo.24598188)

**Repository name:** `ckd-blood-panel-availability`  
**Authors:** Sihabul Islam Safin and Ferdous Ara  
**Affiliation:** Department of Computer Science & Engineering, BGC Trust University Bangladesh, Chattogram, Bangladesh  
**Research status:** Materials prepared for a submitted original research manuscript. The public GitHub repository and Zenodo archive are available; the manuscript itself has not yet been assigned a publication DOI.

## Overview

This repository contains the analysis materials for:

> **Chronic Kidney Disease Classification Under Simulated Loss of Four Hematological Measurements: A Paired Comparison of Masked and Reduced-Feature Models**

The study uses the UCI Chronic Kidney Disease dataset to compare two ways of handling the simultaneous unavailability of four hematological measurements:

- **Condition A — Recorded inputs:** evaluate a model using the eligible predictors as recorded.
- **Condition B — Panel masked:** apply the Condition A model after masking hemoglobin (`hemo`), packed cell volume (`pcv`), blood red cell count (`rbcc`) and white blood cell count (`wbcc`) in held-out records.
- **Condition C — Reduced-feature retraining:** retrain the same model family without those four measurements or their missingness indicators, then evaluate the same held-out records.

Logistic Regression is the primary model and Random Forest is the secondary model. The endpoint is the dataset's **recorded binary CKD status**.

## Dataset

The analysis includes all **400 records** in the UCI dataset: **250 CKD** and **150 non-CKD**. The source contains 24 predictors and one outcome field. The primary analysis excludes the anaemia field (`ane`), leaving 23 eligible predictors in Conditions A and B and 19 retained predictors in Condition C.

The included file `data/uci_ckd_normalized.csv` is the normalized working copy used in the analysis, not a byte-for-byte copy of UCI's downloadable source file. It preserves source row order and supplied values, trims outer whitespace, standardizes missing-value markers and uses UTF-8/LF formatting. No imputation, rounding or unit conversion was performed when creating this normalized copy.

**Source:** Rubini, L., Soundarapandian, P., & Eswaran, P. (2015). *Chronic Kidney Disease*. UCI Machine Learning Repository.  
**Dataset DOI:** [10.24432/C5G020](https://doi.org/10.24432/C5G020)  
**Dataset license:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

See [`data/README.md`](data/README.md) and [`data/data_dictionary.csv`](data/data_dictionary.csv) for provenance and field-level details.

## Experimental design

- Shuffled, stratified five-fold cross-validation.
- Primary split seed: `42`; prespecified stability seeds: `17`, `73` and `101`.
- Identical folds and held-out records are used for paired A/B/C comparisons.
- Fixed classification threshold: `0.50`.
- Preprocessing is fitted inside each training fold.
- Logistic Regression: L2 regularization, `C=1.0`, `lbfgs`, maximum 5,000 iterations.
- Random Forest: 300 trees, Gini criterion, `max_features="sqrt"`, `min_samples_leaf=2`, unlimited depth, bootstrap sampling and model seed `42`.
- No hyperparameter search, threshold optimization, resampling or class weighting.

The full frozen protocol is retained in [`analysis/step1/protocol_lock.md`](analysis/step1/protocol_lock.md). A readable overview is in [`docs/methodology.md`](docs/methodology.md).

## Main primary-split findings

For the paired comparison of Condition C against Condition B on split seed 42:

| Model | False positives (B → C) | False negatives (B → C) |
|---|---:|---:|
| Logistic Regression | 11 → 1 | 0 → 2 |
| Random Forest | 73 → 1 | 0 → 1 |

The reduction in false positives came with additional missed CKD records. This is a dataset-specific trade-off, not evidence of an overall clinical improvement.

The primary Logistic Regression sensitivity difference (C minus B) was **−0.80 percentage points** (descriptive 95% bootstrap interval: −2.00 to 0.00). Its specificity difference was **+6.67 percentage points** (2.67 to 10.67). For Random Forest, the corresponding differences were **−0.40 percentage points** (−1.20 to 0.00) and **+48.00 percentage points** (40.67 to 56.67).

The intervals are based on 2,000 paired, class-stratified bootstrap samples of the fixed seed-42 out-of-fold predictions. They are conditional on those predictions and do not capture all model-refitting or population-sampling uncertainty.

## Reproduce the analyses

The recommended environment is **Python 3.12.14** with the exact package versions in [`requirements.txt`](requirements.txt).

```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell
# .venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python run_all.py
```

`run_all.py` executes the three preserved analysis steps in order:

1. `analysis/step1/audit_data.py` — data audit and dictionary/summary regeneration.
2. `analysis/step2/run_step2.py` — primary split experiment and 2,400 held-out predictions.
3. `analysis/step3/run_step3.py` — paired analysis, sensitivity checks, bootstrap intervals and calibration outputs.

You can also run each step separately from the repository root:

```bash
python analysis/step1/audit_data.py
python analysis/step2/run_step2.py
python analysis/step3/run_step3.py
```

The scripts resolve their working directories from their own file locations. Each step has its own README, pinned requirements file, protocol copy and checksum manifest. The Step 3 package includes the Step 2 prediction reference used for its reproducibility check.

For notebook-based exploration, open `analysis/step2/02_ckd_experiment.ipynb` or `analysis/step3/03_ckd_analysis.ipynb` in Jupyter using the same Python environment. JupyterLab is optional and is not required to run the scripts.

See [`docs/reproduction_guide.md`](docs/reproduction_guide.md) for detailed instructions and output descriptions.

## Repository map

```text
CKD-Blood-Panel-Availability/
├── README.md
├── CITATION.cff
├── CHANGELOG.md
├── LICENSE                         # MIT — original code
├── LICENSE-CC-BY-4.0.md             # CC BY 4.0 — documentation and outputs
├── requirements.txt
├── run_all.py
├── data/
│   ├── README.md
│   ├── uci_ckd_normalized.csv
│   └── data_dictionary.csv
├── docs/
│   ├── data_dictionary.md
│   ├── limitations.md
    │   ├── licensing.md
│   ├── methodology.md
│   └── reproduction_guide.md
├── figures/
│   └── calibration.png
└── analysis/
    ├── step1/   # data audit, frozen protocol and related-work notes
    ├── step2/   # primary experiment, notebook and saved predictions
    └── step3/   # paired analyses, notebooks, results and calibration
```

The original Step 1, Step 2 and Step 3 package contents are preserved in their respective folders. The top-level dataset and calibration figure are convenience copies for navigation and documentation.

## Figures and outputs

The calibration plot is available at [`figures/calibration.png`](figures/calibration.png). The original Step 3 output is retained at [`analysis/step3/outputs/calibration.png`](analysis/step3/outputs/calibration.png).

Important machine-readable outputs include:

- `analysis/step2/outputs/held_out_predictions.csv`
- `analysis/step2/outputs/confusion_counts.csv`
- `analysis/step2/outputs/fold_assignments.csv`
- `analysis/step3/outputs/held_out_predictions.csv`
- `analysis/step3/outputs/condition_metrics.csv`
- `analysis/step3/outputs/paired_counts.csv`
- `analysis/step3/outputs/paired_intervals_seed42.csv`
- `analysis/step3/outputs/calibration_bins_seed42.csv`
- `analysis/step3/outputs/changed_records_seed42.csv`

Read the corresponding Step 2 and Step 3 READMEs before interpreting the outputs. Repeated split evaluations and overlapping subgroups must not be counted as independent records.

## Reproducibility test status

The complete pipeline was run twice from a fresh archive extraction. The regenerated analysis tables and calibration figure were byte-identical to the supplied outputs. The independent test used Python 3.13.5 with the exact pinned package versions; the supplied original run manifests record Python 3.12.14. The Step 3 primary-prediction reference check passed across these environments. A GitHub Actions workflow is included to run the full pipeline under Python 3.12.14 after this update is pushed. See [`docs/reproducibility_test_report.md`](docs/reproducibility_test_report.md) for the full test record and the remaining exact-version confirmation.

## Scope and limitations

This is a secondary computational analysis of one public dataset. The source has no patient identifier, so patient-level independence cannot be verified. The outcome is the dataset's recorded binary CKD label; the data do not establish CKD chronicity, stage, progression or incident disease. The simulated masking experiment may not reproduce the timing or reasons for missing laboratory tests in routine care. Missingness patterns are associated with the recorded label in this dataset, but the analysis does not establish causality.

The results are internal evaluations, not external validation or evidence of clinical utility. They should not be used to make clinical decisions. See [`docs/limitations.md`](docs/limitations.md).

## Release history

See [`CHANGELOG.md`](CHANGELOG.md) for version history. Release `v1.0.1` is archived on Zenodo. Its version-specific DOI is [10.5281/zenodo.24598189](https://doi.org/10.5281/zenodo.24598189). The Concept DOI [10.5281/zenodo.24598188](https://doi.org/10.5281/zenodo.24598188) resolves to the latest version of this software archive.

## Citation

If you use this repository, cite the software using [`CITATION.cff`](CITATION.cff). For the archived `v1.0.1` release, use this version-specific citation:

> Safin, S. I., & Ara, F. (2026). *CKD Classification Under Simulated Loss of Four Hematological Measurements: Research Code and Analysis Materials* (Version v1.0.1) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24598189

For a citation that resolves to the latest archived version, use the [Zenodo Concept DOI](https://doi.org/10.5281/zenodo.24598188). The manuscript itself has not yet been assigned a publication DOI. The UCI dataset should also be cited using its DOI, [10.24432/C5G020](https://doi.org/10.24432/C5G020).

## Licenses

The authors have approved the following licenses for the original research materials:

- **MIT License:** original Python source code, Jupyter notebooks and executable workflow/configuration files. See [`LICENSE`](LICENSE).
- **CC BY 4.0:** original project documentation, figures and generated research outputs, to the extent the authors hold the relevant rights. See [`LICENSE-CC-BY-4.0.md`](LICENSE-CC-BY-4.0.md).
- **UCI dataset:** the normalized dataset is redistributed under the upstream UCI dataset's CC BY 4.0 license and attribution requirements. See [`data/README.md`](data/README.md).

Third-party material and software dependencies retain their own licenses. The license scopes, exclusions and recommended attribution are documented in [`docs/licensing.md`](docs/licensing.md).
