"""Run Step 3 from the frozen Step 1 data and Step 2 predictions."""
from importlib.metadata import version
import json
import platform
from experiments import ROOT, run_experiments
from paired_analysis import build_tables, compute_intervals, BOOT_SEED, N_BOOT
from calibration_figure import plot_calibration


def main():
    out = ROOT / "outputs"
    out.mkdir(exist_ok=True)
    pred = run_experiments()
    pred.to_csv(out / "held_out_predictions.csv", index=False, float_format="%.17g")
    tables = build_tables(pred)
    tables["paired_intervals_seed42"] = compute_intervals(pred)
    for name, frame in tables.items():
        frame.to_csv(out / (name + ".csv"), index=False, float_format="%.15g")
    plot_calibration(tables["calibration_bins_seed42"], out / "calibration.png")
    settings = {"primary_split_seed":42, "alternative_split_seeds":[17, 73, 101], "forest_seed":42,
                "bootstrap_draws": N_BOOT, "bootstrap_seed":BOOT_SEED, "threshold":0.5,
                "analysis_unit":"source record", "bootstrap_condition":"fixed seed-42 out-of-fold predictions",
                "positive_label":"ckd", "missingness_control":"primary split, 23 binary missing flags, natural inputs, anaemia excluded",
                "python":platform.python_version(), "environment":{k:version(k) for k in
                    ["numpy","pandas","scikit-learn","matplotlib","scipy","joblib","threadpoolctl"]}}
    (out / "run_manifest.json").write_text(json.dumps(settings, indent=2)+"\n", encoding="utf-8")
    print(tables["paired_intervals_seed42"].query("term == 'C_minus_B' and metric in ['sensitivity', 'specificity']").to_string(index=False))


if __name__ == "__main__":
    main()
