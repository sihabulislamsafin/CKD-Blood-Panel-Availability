# Data dictionary

The full field-level data dictionary is supplied as [`../data/data_dictionary.csv`](../data/data_dictionary.csv). It records source field names, codebook aliases, descriptions, units or levels, analysis role and missingness counts.

## Predictor fields

| Field | Description | Type / role in primary analysis |
|---|---|---|
| `age` | Age | Numeric; retained |
| `bp` | Blood pressure | Numeric; retained |
| `sg` | Urine specific gravity | Categorical; retained |
| `al` | Urine albumin | Categorical; retained |
| `su` | Urine sugar | Categorical; retained |
| `rbc` | Urine red-cell status | Categorical; retained |
| `pc` | Urine pus-cell status | Categorical; retained |
| `pcc` | Pus-cell clumps | Categorical; retained |
| `ba` | Bacteria | Categorical; retained |
| `bgr` | Random blood glucose | Numeric; retained |
| `bu` | Blood urea | Numeric; retained |
| `sc` | Serum creatinine | Numeric; retained |
| `sod` | Sodium | Numeric; retained |
| `pot` | Potassium | Numeric; retained |
| `hemo` | Hemoglobin | Numeric; masked in B and omitted in C |
| `pcv` | Packed cell volume | Numeric; masked in B and omitted in C |
| `wbcc` | White blood cell count | Numeric; masked in B and omitted in C |
| `rbcc` | Blood red blood cell count | Numeric; masked in B and omitted in C |
| `htn` | Hypertension | Categorical; retained |
| `dm` | Diabetes mellitus | Categorical; retained |
| `cad` | Coronary artery disease | Categorical; retained |
| `appet` | Appetite | Categorical; retained |
| `pe` | Pedal edema | Categorical; retained |
| `ane` | Anaemia | Categorical; excluded from the primary analysis |

The `class` field is the recorded binary outcome (`ckd` or `notckd`), not a predictor.

## Important naming distinction

`rbc` means **urine red-cell status**. `rbcc` means **blood red blood cell count**. The simulated four-measurement outage masks `rbcc`, not `rbc`.

## Source limitations

Units and category levels are reproduced from the supplied UCI data dictionary. Where the UCI description does not specify a unit (for example, `pcv`), this documentation does not infer one.
