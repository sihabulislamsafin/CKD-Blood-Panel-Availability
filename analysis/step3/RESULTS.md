# CKD classification under a simulated blood panel outage

## Main finding

On the primary split, training Logistic Regression without the four blood count results corrected ten non-CKD false positives and introduced two missed CKD cases. The affected CKD records were source rows 183 and 189. Both had two panel measurements present before masking. No previously missed CKD record was recovered and no new false positive appeared in this comparison. All twelve changes occurred among the 355 records with some original panel information.

The primary contrast uses the same held-out records and the same 0.50 decision threshold. Condition A uses the original inputs. Condition B masks haemoglobin, packed cell volume, blood red cell count and white cell count in A's fitted model. Condition C refits the same model family without those four fields or their missingness indicators. The outcome is the recorded CKD label.

## Error counts and uncertainty

| Model, seed 42 | A: missed CKD / false positives | B: missed CKD / false positives | C: missed CKD / false positives | C minus B sensitivity, pp [95% interval] | C minus B specificity, pp [95% interval] |
| --- | --- | --- | --- | --- | --- |
| Logistic Regression | 2 / 0 | 0 / 11 | 2 / 1 | −0.80 [−2.00, 0.00] | +6.67 [+2.67, +10.67] |
| Random Forest | 1 / 2 | 0 / 73 | 1 / 1 | −0.40 [−1.20, 0.00] | +48.00 [+40.67, +56.67] |

pp = percentage points. Each row represents 250 CKD and 150 non-CKD records per condition. The primary endpoint is the Logistic Regression sensitivity contrast. Its interval includes zero. The descriptive intervals come from 2,000 class-stratified paired record bootstrap draws, seed 20261125, conditional on the fixed primary predictions. They do not cover the full uncertainty of refitting or moving to another population.

Masking alone (A to B) recovered two CKD records and added eleven false positives with Logistic Regression. In Random Forest it recovered one CKD record and added 71 false positives. When the 45 originally panel-absent records passed through A and B, probabilities matched exactly in the primary run. For the refitted C versus B, Logistic Regression decisions matched on all 45. Random Forest corrected two false positives within that subgroup, which contains just three non-CKD records.

## Which decisions changed

Record IDs are one-based input data row numbers after the CSV header. They are not clinical identifiers. In the primary Logistic Regression comparison, the CKD probabilities for rows 183 and 189 changed from 0.720 to 0.297 and from 0.758 to 0.434. The ten corrected non-CKD records were 281, 284, 296, 304, 310, 316, 323, 337, 350 and 382. Each originally had all four panel measurements. The changed-records CSV contains both directions of error, fold, original panel availability and the two probabilities for every threshold crossing across both contrasts and both model families.

## Split stability

| Split seed | Logistic Regression: CKD recovered / newly missed, B to C | Logistic Regression: false positives avoided / introduced | Random Forest: CKD recovered / newly missed | Random Forest: false positives avoided / introduced |
| --- | --- | --- | --- | --- |
| 42 (primary) | 0 / 2 | 10 / 0 | 0 / 1 | 72 / 0 |
| 17 | 0 / 3 | 8 / 0 | 0 / 1 | 61 / 0 |
| 73 | 1 / 2 | 13 / 0 | 0 / 1 | 56 / 0 |
| 101 | 0 / 3 | 10 / 0 | 0 / 1 | 83 / 0 |

For Logistic Regression, the sensitivity change ranged from −1.20 to −0.40 percentage points and the specificity change ranged from +5.33 to +8.67 across the four splits. The splits reuse the same 400 records. These are separate sensitivity checks.

## Anaemia, missingness and calibration

- Restoring the anaemia flag on seed 42 left every thresholded Logistic Regression decision unchanged in A, B and C. For Random Forest, B yielded 80 false positives with anaemia restored (73 originally). C still yielded one missed CKD and one false positive.
- The Logistic Regression control used 23 observed/missing flags without lab readings or clinical feature values. On the unaltered primary folds its ROC-AUC was 0.8499, with 196/250 CKD and 127/150 non-CKD labels correctly classified at 0.50. The availability of tests carried information about the recorded label here. The data do not establish why tests were missing or what fraction of the main-model effect arose from this association.
- Logistic Regression's Brier score changed from 0.0060 (A) to 0.0324 (B) to 0.0086 (C). Random Forest's scores were 0.0105, 0.1046 and 0.0119. Lower Brier scores indicate less squared probability error. Random Forest B had ROC-AUC 0.9992, yet 73 false positives at the fixed threshold. Among its 103 records assigned probabilities from 0.40 to below 0.60, none carried the CKD label. The calibration figure displays every nonempty bin and the number of records in each bin; several bins are small.

## Interpretation

The larger and more reproducible change in this benchmark was the number of non-CKD records flagged by the full model during the simulated outage. The reduced model usually corrected many of these errors at a small observed cost in CKD sensitivity. This finding is specific to this dataset, label definition, threshold and simulated loss of four measurements. Source records have no patient identifier, so person-level independence cannot be verified. Clinical use or external performance would require separate evidence.
