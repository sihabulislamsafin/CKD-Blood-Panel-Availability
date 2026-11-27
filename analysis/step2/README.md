# CKD experiment — Step 2

This package runs the primary split of the four-field blood panel experiment on 400 records. The endpoint is the recorded CKD class. The comparison is internally validated and uses simulated unavailability of the panel. Each held-out record contributes one prediction in each of three conditions for Logistic Regression and Random Forest. A row in the outputs refers to one source record. The dataset has no patient identifier.

## Run the notebook

1. Extract the ZIP and open the folder containing `02_ckd_experiment.ipynb`.
2. Use Python 3.12 and the analysis packages in `requirements.txt`. If installing them in a new environment, run `python -m pip install -r requirements.txt`.
3. In a Jupyter environment using that Python interpreter, open the notebook and choose **Run All**. Keep the included `data` folder beside it. From a terminal, `python run_step2.py` runs the exact same Python cells and writes the same files. The included notebook contains the outputs recorded during an actual run of these cells. The analysis uses the local data file.

## Read the experiment

- **A — Recorded inputs.** Use the 23 eligible fields as observed.
- **B — Simulated panel outage.** Apply A's fitted pipeline after setting haemoglobin, packed cell volume, blood red cell count and white cell count to missing for each held-out record.
- **C — Reduced model.** Fit a second pipeline on the same training rows using the 19 retained fields. Score the same held-out records.
- The anaemia field is excluded throughout. The positive label is CKD and the classification threshold is 0.50. Numeric features are imputed and, for Logistic Regression, scaled within the training fold. Category levels are learned inside each training fold. Every included field has its own missingness indicator.
- All six evaluations use the same shuffled, stratified five-fold partition with seed 42. With 50 CKD and 30 non-CKD records in every validation fold, the confusion counts across folds have denominators of 250 and 150, respectively. The 2,400 prediction rows represent 400 records assessed repeatedly under the six conditions.
- The protocol reproduced in `protocol_lock.md` also describes later analyses. This release contains the single primary split. Uncertainty intervals, record-paired error analysis and sensitivity checks are scheduled for Step 3.

## Files

| File | Contents |
| --- | --- |
| 02_ckd_experiment.ipynb | Data verification, fold construction, preprocessing, models, held-out inference and integrity checks |
| outputs/fold_assignments.csv | One-based source record key, assigned validation fold (1–5), label, and number of originally observed panel fields (0–4) |
| outputs/held_out_predictions.csv | Same record metadata, model family, condition A/B/C, probability of CKD, and integer prediction at 0.50 |
| outputs/confusion_counts.csv | True positives (TP), false negatives (FN), false positives (FP) and true negatives (TN), by model and condition |
| outputs/run_manifest.json | Input checksum, feature lists, threshold, seed, runtime versions and A/B equality check on the 45 records with no panel information |
| protocol_lock.md | Step 1 protocol used for this run |
| data/uci_ckd.csv | Normalized UCI input used in Step 1 |
| SHA256SUMS.txt | Checksums of the packaged files |

## Dataset attribution

Rubini, L., Soundarapandian, P., and Eswaran, P. (2015). *Chronic Kidney Disease*. UCI Machine Learning Repository. The Step 1 copy retains source row order and values, trims field whitespace and standardizes the missing marker and line endings. [Dataset](https://doi.org/10.24432/C5G020) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
