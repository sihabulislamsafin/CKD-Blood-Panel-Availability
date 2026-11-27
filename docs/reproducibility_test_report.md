# Reproducibility test report

**Repository draft:** CKD-Blood-Panel-Availability  
**Test date:** 27 November 2026  
**Test scope:** Fresh archive extraction, full command-line pipeline, regenerated outputs and manuscript result checks.

## Result summary

The complete repository pipeline ran successfully twice from a freshly extracted copy of the repository archive. Both runs returned exit code `0`.

| Check | Result |
|---|---|
| Archive integrity | Passed |
| Root and step-level SHA-256 manifests before execution | Passed |
| Step 1 data audit | Passed |
| Step 2 primary experiment | Passed |
| Step 3 paired analysis and sensitivity checks | Passed |
| Step 3 primary-prediction reference check | Passed |
| Regenerated analysis outputs vs archived outputs | Byte-identical |
| Repeated full-pipeline run | Passed |

## Runtime used for this independent test

The test runner used Python **3.13.5** with the exact package versions pinned in the repository's root `requirements.txt`:

- NumPy 2.3.5
- pandas 2.2.3
- scikit-learn 1.8.0
- SciPy 1.17.0
- joblib 1.5.3
- threadpoolctl 3.6.0
- Matplotlib 3.10.8

The supplied Step 2 and Step 3 run manifests record the original analysis environment as Python **3.12.14**. Python 3.12.14 was not available in the independent test runner, so this test does not claim a fresh execution under that exact patch release.

However, the Step 3 code contains a strict check against the bundled Step 2 primary-split prediction reference. On this Python 3.13.5 run, the record/model/condition/fold/label/prediction identities matched exactly and the predicted probabilities matched the saved reference within an absolute tolerance of `1e-12` (zero relative tolerance). The saved reference is part of the supplied research package, whose Step 2 run manifest records Python 3.12.14.

A GitHub Actions workflow is included at `.github/workflows/reproducibility.yml` to run the full pipeline under Python 3.12.14 after this update is pushed to GitHub. Its result will be a separate CI confirmation and is not represented as already passed here.

## Pipeline execution

The following command was run from the repository root twice:

```bash
python run_all.py
```

It executed, in order:

1. `analysis/step1/audit_data.py`
2. `analysis/step2/run_step2.py`
3. `analysis/step3/run_step3.py`

No network download is needed during the analysis: the normalized dataset and Step 2 reference predictions are included in the repository.

## Data audit reproduced

- 400 source records.
- 250 recorded CKD and 150 recorded non-CKD labels.
- 24 predictor fields.
- 1,012 missing predictor cells out of 9,600 (10.54%).
- 355 records with at least one of the four panel measurements observed.
- 45 records with all four panel measurements absent.
- No exact duplicate full rows or predictor vectors detected by the supplied audit.
- The normalized CSV SHA-256 remained `48e22a20df71f3996cdc4b48ee201fb52dae0d4352d4908eded3d6566abed3f3`.

## Primary results reproduced

For split seed 42 at the fixed 0.50 threshold:

| Model | Condition | TP | FN | FP | TN |
|---|---|---:|---:|---:|---:|
| Logistic Regression | A — Recorded inputs | 248 | 2 | 0 | 150 |
| Logistic Regression | B — Panel masked | 250 | 0 | 11 | 139 |
| Logistic Regression | C — Reduced-feature | 248 | 2 | 1 | 149 |
| Random Forest | A — Recorded inputs | 249 | 1 | 2 | 148 |
| Random Forest | B — Panel masked | 250 | 0 | 73 | 77 |
| Random Forest | C — Reduced-feature | 249 | 1 | 1 | 149 |

The four split-seed paired changes, missingness-only model and anaemia-restored sensitivity analysis also reproduced the values in the supplied Step 3 output tables. In particular:

- Missingness-only Logistic Regression ROC-AUC: `0.849853` (reported as 0.8499).
- With anaemia restored, Random Forest Condition B had 80 false positives; Condition C had one false negative and one false positive.
- The paired seed-42 bootstrap intervals were regenerated with 2,000 paired, class-stratified resamples.

## Byte-level output comparison

After execution, the regenerated files below were byte-identical to the corresponding outputs in the supplied repository archive:

- Step 1 data dictionary and audit summary.
- Step 2 fold assignments, 2,400 held-out predictions and confusion counts.
- Step 3 12,400 held-out evaluations, condition metrics, paired counts, changed-record table, paired intervals, calibration bins and calibration figure.

This includes the generated calibration PNG.

## Interpretation

This is a computational reproducibility check on the supplied dataset and analysis package. It is not external validation, clinical validation or evidence of clinical utility. The limitations in [`limitations.md`](limitations.md) continue to apply.

## Remaining confirmation

The independent local run establishes that the bundled pipeline executes and regenerates the supplied outputs in the tested environment. The exact Python 3.12.14 run is delegated to the included GitHub Actions workflow; once the workflow completes successfully on GitHub, its CI result can be recorded separately.
