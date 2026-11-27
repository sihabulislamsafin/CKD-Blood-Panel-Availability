# Interpretation and limitations

The findings should be interpreted within the limits of the source data and the simulated experiment.

1. **Single small public dataset.** The analysis uses one dataset of 400 records (250 CKD and 150 non-CKD). Repeated split seeds reuse the same records and are sensitivity checks, not independent replications.
2. **No patient identifiers.** The dataset does not allow verification that each record represents a distinct person. Analyses are therefore at the source-record level.
3. **Recorded binary outcome only.** The source label does not establish the duration of kidney abnormalities, CKD stage, progression, incident disease or a clinically adjudicated reference standard.
4. **Simulated measurement outage.** Masking values in held-out records isolates one defined feature-availability scenario. It may not reproduce the real-world timing, reasons or patterns of missing laboratory tests.
5. **Missingness is informative in this dataset.** Missingness-only modelling shows an association between documentation patterns and the recorded label. This does not establish causation or show that the same association will hold in other settings.
6. **Conditional bootstrap intervals.** The reported intervals resample fixed out-of-fold predictions. They do not capture all variability from refitting models or sampling a new population.
7. **Fixed threshold and model choices.** The 0.50 threshold and model hyperparameters were fixed for this benchmark; they were not selected through clinical decision analysis or broad hyperparameter optimization.
8. **Limited calibration evidence.** Some calibration bins contain few records, so bin-level observed fractions are descriptive.
9. **No external validation or clinical utility assessment.** The results are not evidence of diagnostic performance in clinical practice and must not be used for clinical decisions.

Independent external validation in clinically characterized cohorts, with patient-level identifiers and documented test timing and reasons for missingness, would be needed before considering clinical applications.
