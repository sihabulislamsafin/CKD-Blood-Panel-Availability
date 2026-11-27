# Reproduction guide

## Recommended environment

- Python: **3.12.14**
- Install the exact pinned packages from the repository root:

```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell
# .venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run the complete pipeline

From the repository root:

```bash
python run_all.py
```

This runs the three analysis packages sequentially. It does not download data; all required normalized data and the Step 2 reference predictions are included.

## Run one step at a time

```bash
python analysis/step1/audit_data.py
python analysis/step2/run_step2.py
python analysis/step3/run_step3.py
```

### Step 1 — Data audit

`analysis/step1/audit_data.py` audits the normalized UCI data and regenerates the data dictionary and JSON audit summary under `analysis/step1/audit/`. The script uses only the Python standard library.

### Step 2 — Primary experiment

`analysis/step2/run_step2.py` executes the code cells in `02_ckd_experiment.ipynb` in order. It writes fold assignments, held-out predictions, confusion counts and a run manifest under `analysis/step2/outputs/`.

The 2,400 prediction rows represent 400 source records evaluated under three conditions for two model families.

### Step 3 — Paired analysis

`analysis/step3/run_step3.py` refits the experiments, checks the primary split against the bundled Step 2 prediction reference, runs the prespecified sensitivity analyses, computes paired bootstrap intervals and regenerates the calibration figure. It writes the result tables and figure under `analysis/step3/outputs/`.

The 12,400 prediction rows represent evaluations across the standard split seeds and the two prespecified sensitivity settings. They are repeated evaluations of the same 400 source records, not 12,400 independent patients.

## Notebooks

For interactive review, open either notebook in Jupyter:

- `analysis/step2/02_ckd_experiment.ipynb`
- `analysis/step3/03_ckd_analysis.ipynb`

JupyterLab is optional. If needed, install it separately with `python -m pip install jupyterlab`, then launch `jupyter lab` from the repository root.

## Outputs to inspect

- Step 2: `outputs/fold_assignments.csv`, `outputs/held_out_predictions.csv`, `outputs/confusion_counts.csv` and `outputs/run_manifest.json`.
- Step 3: `outputs/condition_metrics.csv`, `outputs/paired_counts.csv`, `outputs/paired_intervals_seed42.csv`, `outputs/calibration_bins_seed42.csv`, `outputs/changed_records_seed42.csv`, `outputs/held_out_predictions.csv` and `outputs/calibration.png`.

Each analysis folder includes its own README describing the columns and interpretation of its outputs.
