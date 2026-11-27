# Study methodology

## Study design and endpoint

This repository contains a secondary computational analysis of the UCI Chronic Kidney Disease dataset. All 400 records with an observed class label were included: 250 records labelled CKD and 150 labelled non-CKD. The endpoint is the dataset's recorded binary CKD status. The source does not provide patient identifiers, so the unit of analysis is the source record and patient-level independence cannot be confirmed.

The primary analysis excludes the anaemia field (`ane`) because its timing relative to the four hematological measurements is not documented in the dataset description. This leaves 23 eligible predictors: 11 numeric and 12 categorical.

## Experimental conditions

The four measurements treated as unavailable are hemoglobin (`hemo`), packed cell volume (`pcv`), blood red cell count (`rbcc`) and white blood cell count (`wbcc`). The `rbc` variable is urine red-cell status and is distinct from `rbcc`; it remains available.

- **A — Recorded inputs:** fit a model on the 23 eligible predictors and evaluate held-out records as recorded.
- **B — Panel masked:** reuse the complete fitted Condition A pipeline, but set the four panel measurements to missing in held-out records before prediction. Missingness indicators are calculated from the input as presented to the model in that condition. The model is not retrained.
- **C — Reduced-feature retraining:** fit a separate model on the same training records after removing the four panel measurements and their missingness indicators. Evaluate the same held-out records using the 19 retained predictors.

All three conditions use the same train/validation partitions for paired comparisons.

## Preprocessing

All learned preprocessing is fitted within each training fold.

- Numeric missing values are imputed with the training-fold median.
- Numeric variables are standardized for Logistic Regression and left unscaled for Random Forest.
- Categorical missing values are imputed with the training-fold most frequent category.
- Categorical variables are one-hot encoded; categories not seen during training are ignored in the held-out fold.
- Each included predictor receives a binary missingness indicator, computed before imputation from the input presented under that condition.

No records are removed because of missing predictor values.

## Models

**Primary model — Logistic Regression:** L2 regularization, `C=1.0`, `lbfgs` solver, intercept enabled and maximum 5,000 iterations.

**Secondary model — Random Forest:** 300 trees, Gini impurity, `max_features="sqrt"`, `min_samples_leaf=2`, unlimited depth, bootstrap sampling, model random seed 42 and one computational worker.

The classification threshold is fixed at 0.50 for every model and condition. The analysis does not perform hyperparameter search, threshold optimization, resampling or class weighting.

## Validation and paired analysis

Internal validation uses shuffled, stratified five-fold cross-validation. Seed 42 is the primary partition. The experiment is repeated with seeds 17, 73 and 101 as prespecified split-stability checks. Within each seed, model families and conditions share the same fold assignments. Each source record receives one out-of-fold prediction per model and condition.

The primary estimand is the difference in CKD sensitivity between Condition C and Condition B, in percentage points. The analysis also reports specificity, TP/FN/TN/FP counts, directional changes in false-negative and false-positive classifications, ROC-AUC and Brier score. Calibration is summarized in five fixed-width probability bins: [0, 0.2), [0.2, 0.4), [0.4, 0.6), [0.6, 0.8) and [0.8, 1.0].

For the primary split, 95% percentile intervals are estimated from 2,000 paired, class-stratified bootstrap samples of the fixed out-of-fold predictions, using bootstrap seed 20261125. The same sampled record indices are used across conditions and model families. These intervals are conditional on the saved out-of-fold predictions; they do not include all uncertainty from model refitting or sampling a new population.

## Prespecified sensitivity analyses

1. Restore the anaemia indicator (`ane`) and repeat Conditions A, B and C on the primary split.
2. Fit a Logistic Regression model using only the 23 binary observed/missing indicators for the eligible predictors, without measured values. This assesses how strongly documentation patterns are associated with the recorded class in this dataset.

## Software environment

The manuscript analysis records Python 3.12.14 and the package versions pinned in the root `requirements.txt`. The individual Step 2 and Step 3 packages retain their own `requirements.txt`, run manifests and source notebooks.
