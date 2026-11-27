# Source-package provenance

The `analysis/step1`, `analysis/step2` and `analysis/step3` directories were assembled from the three ZIP archives supplied by the corresponding author:

- `CKD_Step_1.zip`
- `CKD_Step_2.zip`
- `CKD_Step_3.zip`

The files inside each step directory are retained in their original package layout so the included scripts continue to resolve their data and output paths relative to the script location. The top-level `data/uci_ckd_normalized.csv` and `figures/calibration.png` are convenience copies; the authoritative step-specific copies remain in their original analysis folders.

The original ZIP archives are not nested inside this repository. Each step directory retains its supplied `SHA256SUMS.txt` manifest. A repository-wide checksum manifest is also supplied at the root.
