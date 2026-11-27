# Data provenance and handling

## Source dataset

Rubini, L., Soundarapandian, P., & Eswaran, P. (2015). *Chronic Kidney Disease*. UCI Machine Learning Repository, dataset 336.

- Dataset DOI: https://doi.org/10.24432/C5G020
- UCI dataset page: https://archive.ics.uci.edu/dataset/336/chronic+kidney+disease
- Official tabular CSV: https://archive.ics.uci.edu/static/public/336/data.csv
- Upstream dataset license: Creative Commons Attribution 4.0 International (CC BY 4.0): https://creativecommons.org/licenses/by/4.0/

## Included file

`uci_ckd_normalized.csv` is the normalized working copy used by the analyses. It preserves the 400 source records, source row order, 24 predictor columns and the `class` outcome. During normalization, outer field whitespace was trimmed, blank/question-mark/textual-NaN values were represented by a common `NaN` marker, and UTF-8 encoding with LF line endings was used. Supplied numeric values were not rounded, converted or imputed.

This file is not byte-identical to the upstream download. Its SHA-256 checksum is:

`48e22a20df71f3996cdc4b48ee201fb52dae0d4352d4908eded3d6566abed3f3`

The same normalized CSV is included inside the Step 1, Step 2 and Step 3 analysis folders because the original scripts are self-contained and resolve data paths relative to their own folders.

## Audit summary

- 400 records: 250 CKD and 150 non-CKD.
- 24 predictors; 1,012 missing predictor cells out of 9,600 (10.54%).
- No exact duplicate full records or duplicate predictor vectors were found after normalization.
- The source provides no patient identifier.
- The four panel fields are `hemo`, `pcv`, `rbcc` and `wbcc`.
- 355 records have at least one of these four measurements observed; 45 have all four absent.

See `data_dictionary.csv` for the variable descriptions and missing-value counts. The complete audit is retained in `../analysis/step1/audit/summary.json`.

## Attribution

If you redistribute the normalized dataset, retain the UCI dataset attribution and comply with the upstream CC BY 4.0 license. Do not describe the normalized file as an original, byte-for-byte UCI download.
