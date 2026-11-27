<div align="center">

# Chronic Kidney Disease Classification Under Simulated Loss of Four Hematological Measurements

**A Paired Comparison of Masked and Reduced-Feature Models**

Sihabul Islam Safin · Ferdous Ara

Department of Computer Science & Engineering, BGC Trust University Bangladesh, Chattogram, Bangladesh

[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.24598188-1682D4?logo=zenodo&logoColor=white)](https://doi.org/10.5281/zenodo.24598188)
![Python](https://img.shields.io/badge/Python-3.12.14-3776AB?logo=python&logoColor=white)
![Code license](https://img.shields.io/badge/code-MIT-green)
![Docs license](https://img.shields.io/badge/docs%20%26%20outputs-CC%20BY%204.0-lightgrey)

[Summary](#summary) · [Data](#data) · [Design](#study-design) · [Results](#principal-results-split-seed-42-condition-c-versus-condition-b) · [Reproduce](#reproducing-the-analysis) · [Limitations](#scope-and-limitations) · [Cite](#citation)

</div>

---

| | |
|---|---|
| **Repository** | `ckd-blood-panel-availability` |
| **Status** | Code and analysis materials for a submitted research manuscript. The GitHub repository and Zenodo archive are public. The manuscript has not yet been assigned a DOI. |

## Contents

1. [Summary](#summary)
2. [Data](#data)
3. [Study design](#study-design)
4. [Principal results](#principal-results-split-seed-42-condition-c-versus-condition-b)
5. [Reproducing the analysis](#reproducing-the-analysis)
6. [Repository layout](#repository-layout)
7. [Outputs](#outputs)
8. [Reproducibility verification](#reproducibility-verification)
9. [Scope and limitations](#scope-and-limitations)
10. [Citation](#citation)
11. [Licensing](#licensing)

---

## Summary

This repository accompanies the manuscript:

> **Chronic Kidney Disease Classification Under Simulated Loss of Four Hematological Measurements: A Paired Comparison of Masked and Reduced-Feature Models**

Laboratory panels are often incomplete in routine care. Using the UCI Chronic Kidney Disease dataset, we ask what happens to a classifier when four hematological measurements are unavailable at the same time: hemoglobin (`hemo`), packed cell volume (`pcv`), red blood cell count (`rbcc`) and white blood cell count (`wbcc`). We compare two ways of handling the loss against a common baseline, using identical folds and identical held-out records.

| Condition | Description |
|---|---|
| **A. Recorded inputs** | The model is evaluated on the eligible predictors as recorded. |
| **B. Panel masked** | The Condition A model is applied after the four measurements are masked in held-out records. |
| **C. Reduced-feature retraining** | The same model family is retrained without the four measurements or their missingness indicators, then evaluated on the same held-out records. |

Logistic Regression is the primary model and Random Forest the secondary model. The endpoint is the dataset's recorded binary CKD status.

---

## Data

All 400 records in the UCI dataset are analysed (250 CKD, 150 non-CKD). The source provides 24 predictors and one outcome field. The primary analysis excludes the anaemia field (`ane`), which leaves 23 eligible predictors in Conditions A and B and 19 in Condition C.

`data/uci_ckd_normalized.csv` is a normalized working copy, not a byte-for-byte copy of the UCI download. It keeps the source row order and supplied values, trims outer whitespace, standardizes missing-value markers, and uses UTF-8 encoding with LF line endings. No imputation, rounding or unit conversion was applied.

| | |
|---|---|
| **Source** | Rubini, L., Soundarapandian, P., & Eswaran, P. (2015). *Chronic Kidney Disease*. UCI Machine Learning Repository. |
| **DOI** | [10.24432/C5G020](https://doi.org/10.24432/C5G020) |
| **License** | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |

Provenance and field-level documentation are in [`data/README.md`](data/README.md) and [`data/data_dictionary.csv`](data/data_dictionary.csv).

---

## Study design

| Element | Specification |
|---|---|
| Resampling | Shuffled, stratified five-fold cross-validation |
| Split seeds | Primary: `42`. Prespecified stability seeds: `17`, `73`, `101` |
| Pairing | Conditions A, B and C share folds and held-out records |
| Decision threshold | Fixed at `0.50` |
| Preprocessing | Fitted within each training fold only |
| Logistic Regression | L2 penalty, `C=1.0`, `lbfgs` solver, maximum 5,000 iterations |
| Random Forest | 300 trees, Gini criterion, `max_features="sqrt"`, `min_samples_leaf=2`, unlimited depth, bootstrap sampling, model seed `42` |
| Not used | Hyperparameter search, threshold optimization, resampling, class weighting |

The frozen protocol is in [`analysis/step1/protocol_lock.md`](analysis/step1/protocol_lock.md). A readable summary is in [`docs/methodology.md`](docs/methodology.md).

---

## Principal results (split seed 42, Condition C versus Condition B)

| Model | False positives (B → C) | False negatives (B → C) | Δ sensitivity, pp (95% interval) | Δ specificity, pp (95% interval) |
|---|---:|---:|---:|---:|
| Logistic Regression | 11 → 1 | 0 → 2 | −0.80 (−2.00 to 0.00) | +6.67 (2.67 to 10.67) |
| Random Forest | 73 → 1 | 0 → 1 | −0.40 (−1.20 to 0.00) | +48.00 (40.67 to 56.67) |

Differences are C minus B, in percentage points. Retraining without the four measurements sharply reduced false positives but added a small number of missed CKD records. This is a dataset-specific trade-off and not evidence of overall clinical improvement.

Intervals come from 2,000 paired, class-stratified bootstrap resamples of the fixed seed-42 out-of-fold predictions. They are descriptive and conditional on those predictions. They do not capture uncertainty from model refitting or from population sampling.

---

## Reproducing the analysis

The reference environment is **Python 3.12.14** with the exact package versions listed in [`requirements.txt`](requirements.txt).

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

`run_all.py` runs the three preserved analysis steps in order:

| Step | Script | Purpose |
|:-:|---|---|
| 1 | `analysis/step1/audit_data.py` | Audits the data and regenerates the dictionary and summary tables |
| 2 | `analysis/step2/run_step2.py` | Runs the primary split experiment and writes 2,400 held-out predictions |
| 3 | `analysis/step3/run_step3.py` | Performs the paired analysis, sensitivity checks, bootstrap intervals and calibration outputs |

Each step can also be run on its own from the repository root:

```bash
python analysis/step1/audit_data.py
python analysis/step2/run_step2.py
python analysis/step3/run_step3.py
```

Scripts resolve paths relative to their own location. Each step has its own README, pinned requirements, protocol copy and checksum manifest. The Step 3 package includes the Step 2 prediction reference used for its reproducibility check.

Two notebooks are provided for interactive exploration: `analysis/step2/02_ckd_experiment.ipynb` and `analysis/step3/03_ckd_analysis.ipynb`. Run them in the same environment. JupyterLab is optional and is not needed for the scripts.

Detailed instructions and output descriptions are in [`docs/reproduction_guide.md`](docs/reproduction_guide.md).

---

## Repository layout

```text
ckd-blood-panel-availability/
├── README.md
├── CITATION.cff
├── CHANGELOG.md
├── LICENSE                      # MIT: original code
├── LICENSE-CC-BY-4.0.md         # CC BY 4.0: documentation and outputs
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
    ├── step1/                   # data audit, frozen protocol, related-work notes
    ├── step2/                   # primary experiment, notebook, saved predictions
    └── step3/                   # paired analyses, notebooks, results, calibration
```

The contents of `analysis/step1`, `step2` and `step3` are preserved as originally packaged. The top-level dataset and calibration figure are convenience copies.

---

## Outputs

The calibration plot is at [`figures/calibration.png`](figures/calibration.png). The original is retained at [`analysis/step3/outputs/calibration.png`](analysis/step3/outputs/calibration.png).

Machine-readable outputs:

| Step | File |
|:-:|---|
| 2 | `held_out_predictions.csv`, `confusion_counts.csv`, `fold_assignments.csv` |
| 3 | `held_out_predictions.csv`, `condition_metrics.csv`, `paired_counts.csv`, `paired_intervals_seed42.csv`, `calibration_bins_seed42.csv`, `changed_records_seed42.csv` |

All files are in the `outputs/` folder of the corresponding step. Read the Step 2 and Step 3 READMEs before interpreting them. Repeated split evaluations and overlapping subgroups must not be treated as independent records.

---

## Reproducibility verification

The full pipeline was run twice from a fresh archive extraction. The regenerated analysis tables and calibration figure were byte-identical to the supplied outputs. This independent test used Python 3.13.5 with the exact pinned package versions, whereas the original run manifests record Python 3.12.14. The Step 3 primary-prediction reference check passed across both environments.

A GitHub Actions workflow is included to run the full pipeline under Python 3.12.14 once this update is pushed. The full test record, including the remaining exact-version confirmation, is in [`docs/reproducibility_test_report.md`](docs/reproducibility_test_report.md).

---

## Scope and limitations

This is a secondary computational analysis of a single public dataset.

- The source contains no patient identifier, so patient-level independence cannot be verified.
- The outcome is the recorded binary CKD label. The data do not establish chronicity, stage, progression or incident disease.
- Simulated masking may not reflect the timing or reasons laboratory tests are missing in routine care.
- Missingness patterns are associated with the recorded label in this dataset. No causal relationship is claimed.
- Results are internal evaluations. They are not external validation and are not evidence of clinical utility. They must not be used for clinical decisions.

See [`docs/limitations.md`](docs/limitations.md).

---

## Citation

Cite the software using [`CITATION.cff`](CITATION.cff). For the archived `v1.0.1` release:

> Safin, S. I., & Ara, F. (2026). *CKD Classification Under Simulated Loss of Four Hematological Measurements: Research Code and Analysis Materials* (Version v1.0.1) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24598189

| Reference | DOI |
|---|---|
| Version-specific (`v1.0.1`) | [10.5281/zenodo.24598189](https://doi.org/10.5281/zenodo.24598189) |
| Concept DOI (always the latest version) | [10.5281/zenodo.24598188](https://doi.org/10.5281/zenodo.24598188) |
| UCI dataset | [10.24432/C5G020](https://doi.org/10.24432/C5G020) |

Please cite the UCI dataset alongside this repository. The manuscript has not yet been assigned a publication DOI. Version history is in [`CHANGELOG.md`](CHANGELOG.md).

---

## Licensing

| Material | License |
|---|---|
| Original Python code, notebooks, workflow and configuration files | MIT, see [`LICENSE`](LICENSE) |
| Original documentation, figures and generated outputs (to the extent the authors hold the rights) | CC BY 4.0, see [`LICENSE-CC-BY-4.0.md`](LICENSE-CC-BY-4.0.md) |
| Normalized UCI dataset | CC BY 4.0 under the upstream terms, see [`data/README.md`](data/README.md) |

Third-party material and software dependencies keep their own licenses. License scopes, exclusions and recommended attribution are in [`docs/licensing.md`](docs/licensing.md).
