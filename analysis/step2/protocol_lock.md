# CKD blood panel study protocol v1.0
Dated 25 November 2026. Frozen for the first benchmark analysis after reviewing data structure and descriptive missingness. The freeze precedes fold creation, training and inspection of model predictions. Record the date, rationale and effect of any subsequent change.

## Cohort and target

Use the bundled normalized UCI release, all 400 eligible labeled records (250 CKD, 150 non-CKD). CKD is the positive class. The endpoint is the recorded class. Leave missing predictors in place until fold-local processing. Keep row keys solely for tracking paired predictions. Distinct source patients cannot be verified. Apply internal validation and interpret performance at the record level.

## Conditions

- A. Exclude anaemia (ane) because its timing relative to the blood tests is unknown. Train with the remaining 23 predictors. Predict from each held-out record as observed.
- B. Reuse A's entire fitted pipeline. In a copy of the held-out input, clear hemo, pcv, rbcc, wbcc before transforming the data. Calculate all missingness flags from the input presented in that condition. UCI's rbc denotes red cell status in urine and stays available.
- C. Train a separate model on the same training rows with the four panel predictors and their four flags omitted. Exclude ane as in A and B. Predict on the identical held-out records from the 19 remaining fields.
- Include all 400 records in the primary comparison. Separately describe the 355 records with at least one original panel result (208 CKD, 147 non-CKD) and the 45 with none (42 CKD, 3 non-CKD). For those 45, A and B inputs are identical. Verify that their probabilities match within floating-point precision. C can still differ because it is a separately fitted model.

## Recorded implementation choices

Use shuffled stratified five-fold cross-validation, seed 42. Repeat independently with seeds 17, 73 and 101, report as a stability check. Use identical folds in every paired comparison. Each primary record contributes one out-of-fold prediction per condition. Fit all learned preprocessing inside each training fold. Use all records without oversampling, undersampling, class weights or downstream tuning.

Numeric fields are age, bp, bgr, bu, sc, sod, pot, hemo, pcv, rbcc and wbcc. Median-impute numeric fields using training data. Standardize numeric values for Logistic Regression and leave them unscaled for Random Forest. One-hot encode the categorical variables, including sg, al and su, treating their released levels as categories. Fill categorical gaps with the training mode and allow unknown levels. Append a binary missing flag for each included input, even when its training fold happens to contain no missing entries. Compute flags before imputation. Preserve the flag schema for B.

Primary model: L2 Logistic Regression, C=1, lbfgs, intercept enabled, maximum 5,000 iterations. Secondary model: Random Forest, 300 trees, Gini splits, min_samples_leaf=2, max_features=sqrt, unlimited depth, bootstrap enabled, model seed 42. Use a fixed probability threshold of 0.50, counting equality as positive. Document package versions. No hyperparameter search or threshold optimization is part of this benchmark.

## Analysis

Primary estimate: the difference in CKD sensitivity between C and B (percentage points). Count C-recovered and C-newly-missed cases separately among the 250 CKD rows. For non-CKD rows report new and avoided false positives as well as specificity. Secondary estimates include B minus A, condition-specific confusion counts, ROC-AUC, Brier score and calibration by five fixed-width probability bins. Show the number of records per bin and omit the empirical fraction for empty bins.

Use 2,000 paired, class-stratified bootstrap draws of fixed out-of-fold record predictions, with random seed 20261125. Show descriptive percentile intervals (2.5th and 97.5th percentiles). They condition on fitted predictions, and do not quantify all retraining uncertainty. Never combine repeat-seed predictions as new records. Report sparse or zero disagreements explicitly and avoid claims of equivalence from a narrow or degenerate interval. Interpret change as the effect of simulated data unavailability in this benchmark.

Sensitivity checks: rerun A, B and C with ane restored throughout. On the same primary folds, fit a missingness-only Logistic Regression baseline using binary observed/missing flags of the eligible fields. It measures how informative documentation patterns are. Record all outcomes, including adverse or inconclusive differences.

## Scope of claims

Target a reproducible record-paired comparison of two established strategies under a four-field simulated outage. Report overlap with earlier studies. Treat contribution as a focused benchmark or replication if the same comparison emerges in preceding work. External CKD validation requires a separate cohort with compatible labels and predictor definitions.
