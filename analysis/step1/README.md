# CKD study — Step 1 data and protocol

25 November 2026 • Baseline audit of UCI dataset 336

## What was obtained

Rubini, L., Soundarapandian, P., & Eswaran, P. (2015). *Chronic Kidney Disease* [Dataset]. UCI Machine Learning Repository. [Dataset DOI](https://doi.org/10.24432/C5G020) · [Official tabular CSV](https://archive.ics.uci.edu/static/public/336/data.csv) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The working file preserves the source row order, all 24 predictor fields and the class field. The official CSV text was read in overlapping numbered sections, with all 401 lines covered and matching rows in every overlap. We serialized the records with UTF-8, LF line endings, trimmed outer field whitespace and a common NaN missing-value marker. Numeric values were kept as strings as supplied, without rounding, unit conversion or imputation. These formatting changes explain why the checksum identifies the included normalized CSV. A byte-level checksum for the upstream download was unavailable. The published dataset year is 2015 and the access date is 25 November 2026. UCI supplies the tabular file without a numbered release tag.

## Audit findings

| Measure | CKD | Non-CKD | Total |
| --- | ---: | ---: | ---: |
| Records | 250 | 150 | 400 |
| Complete on all 24 predictors | 43 | 115 | 158 |
| All four blood panel values originally present | 122 | 141 | 263 |
| One to three panel values originally present | 86 | 6 | 92 |
| All four panel values originally absent | 42 | 3 | 45 |
| At least one panel value originally present | 208 | 147 | 355 |

In total 1,012 of 9,600 predictor cells (10.54%) are missing. The source target has no missing values. Full-row and predictor-only duplicate checks found zero exact duplicates after normalization. UCI supplies no patient identifier, so the data do not establish whether any person appears in more than one nonidentical row. Analyze at the record level and disclose this limitation. The 250 CKD records precede the 150 non-CKD records. Row position must remain outside the features.

## How to use the files

- Open **data/uci_ckd.csv** for the working data. Its normalized SHA-256 is 48e22a20df71f3996cdc4b48ee201fb52dae0d4352d4908eded3d6566abed3f3.
- Open **audit/data_dictionary.csv** for names, units or levels, study roles, and counts of missing values overall and separately for CKD and non-CKD. The CSV names wbcc and rbcc correspond to the codebook's wc and rc.
- Read **protocol_lock.md** for the rules chosen before any model is fitted. Open **related_work.md** for the four studies checked and their overlap with this question.
- With Python 3.8 or later, run `python audit_data.py` in this folder to regenerate the dictionary and JSON audit. To check an independently downloaded copy from the official CSV URL, run `python audit_data.py path/to/data.csv --output check` and compare its normalized hash. The source CSV stays intact.
- **SHA256SUMS.txt** lists the checksum of each included file except the manifest itself.

The audit covers data and study design. The next experiment begins after the researcher's instruction to proceed.
