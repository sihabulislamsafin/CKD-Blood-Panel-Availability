# Step 3 paired CKD error analysis

Start with **RESULTS.md** for the findings and **outputs/calibration.png** for the figure. The package includes the frozen protocol, code, input data and Step 2 prediction reference.

## Reproduce

Extract this folder. In Python 3.12, install the packages listed in requirements.txt. Run `python run_step3.py` or open **03_ckd_analysis.ipynb** in a Jupyter Python kernel from the same folder and run its cells. Computation after installation uses the bundled data. The script refits the primary split, checks its predictions against the Step 2 reference, evaluates the prespecified sensitivity analyses, writes the tables and regenerates the figure. The primary split's subsequent analyses use the verified saved Step 2 probabilities.

The four split seeds are 42 (primary), 17, 73 and 101. Random Forest uses model seed 42 for every fit. The anaemia-restored check uses seed 42 in each condition. The missingness-only Logistic Regression uses a 0/1 flag for each of the 23 eligible fields on the unmasked, seed-42 inputs. The same paired stratified bootstrap sample of record indices is used for all primary models and conditions. Percentage intervals condition on the fixed out-of-fold predictions.

## Output guide

| File in outputs/ | Contents |
| --- | --- |
| held_out_predictions.csv | 12,400 evaluations of 400 source records across study settings, models, folds and conditions. Keys are study, split_seed, model, condition and record_id. |
| condition_metrics.csv | Confusion counts, sensitivity, specificity, ROC-AUC and Brier score for each run. The all-record cohort has n=400. The two disjoint subgroups have n=355 and n=45. Sensitivity and specificity are on the 0–1 scale here. |
| paired_counts.csv | Directional case and non-case error changes and net sensitivity/specificity changes, by run and cohort. A positive change in specificity means fewer false positives. |
| changed_records_seed42.csv | One row for each changed threshold decision in the primary runs, with the one-based input row key, fold, original count of panel measurements, before/after probabilities and change direction. A record can change for more than one contrast or model. |
| paired_intervals_seed42.csv | 95% percentile intervals for primary split condition scores and paired differences. Units are percent, percentage points (pp), or 0–1 score as marked. |
| calibration_bins_seed42.csv | Counts, CKD labels, observed rates and average probabilities for five bins on seed 42. Bin boundaries are [0,0.2), [0.2,0.4), [0.4,0.6), [0.6,0.8), [0.8,1]. Empty-bin rates are blank. |
| calibration.png | Calibration of the two model families across all three standard conditions. |
| run_manifest.json | Seeds, settings, bootstrap definition and package versions. |

Counts from overlapping settings or repeated splits must be interpreted separately. **SHA256SUMS.txt** covers every packaged file except the checksum file itself.

## Attribution

Rubini, L., Soundarapandian, P., and Eswaran, P. (2015). *Chronic Kidney Disease*. UCI Machine Learning Repository. The included working copy was normalized in Step 1 by standardizing missing values, trimming field whitespace and using consistent line endings. [Dataset DOI](https://doi.org/10.24432/C5G020) · [CC BY 4.0 license](https://creativecommons.org/licenses/by/4.0/).
