"""Generate paired held-out predictions for the prespecified Step 3 checks."""
from hashlib import sha256
from pathlib import Path
import warnings

import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold
from threadpoolctl import threadpool_limits

from model_pipeline import make_pipeline, NUMERIC

ROOT = Path(__file__).resolve().parent
PANEL = ["hemo", "pcv", "rbcc", "wbcc"]
MODELS = ["Logistic Regression", "Random Forest"]
SEEDS = [42, 17, 73, 101]
KEY = ["record_id", "model", "condition"]


def load_input():
    path = ROOT / "data" / "uci_ckd.csv"
    assert sha256(path.read_bytes()).hexdigest() == "48e22a20df71f3996cdc4b48ee201fb52dae0d4352d4908eded3d6566abed3f3"
    raw = pd.read_csv(path, dtype=str, keep_default_na=False, na_values=["NaN"])
    X = raw.drop(columns="class").copy()
    for col in NUMERIC:
        X[col] = pd.to_numeric(X[col], errors="raise")
    y = raw["class"].map({"ckd": 1, "notckd": 0}).astype(int)
    assert len(y) == 400 and y.sum() == 250
    return X, y


def predictions_for_split(X, y, study, seed):
    """Train both full and reduced pipelines on the same rows of each fold."""
    is_flag_control = study == "missing_flags_only"
    if study != "anaemia_restored":
        X = X.drop(columns="ane")
    reduced_fields = [f for f in X if f not in PANEL]
    observed = X[PANEL].notna().sum(axis=1)
    batches = []
    for fold, (train, test) in enumerate(StratifiedKFold(5, shuffle=True, random_state=seed).split(X, y), 1):
        x_train, x_test = X.iloc[train], X.iloc[test]
        if is_flag_control:
            clf = LogisticRegression(C=1.0, l1_ratio=0.0, solver="lbfgs", max_iter=5000)
            clf.fit(x_train.isna().astype(int), y.iloc[train])
            scoring = [("Logistic Regression", "A", clf, x_test.isna().astype(int))]
        else:
            masked = x_test.copy()
            masked.loc[:, PANEL] = np.nan
            scoring = []
            for model in MODELS:
                full = make_pipeline(model, list(X)).fit(x_train, y.iloc[train])
                reduced = make_pipeline(model, reduced_fields).fit(x_train[reduced_fields], y.iloc[train])
                scoring.extend([(model, "A", full, x_test), (model, "B", full, masked),
                                (model, "C", reduced, x_test[reduced_fields])])
        for model, condition, clf, x_eval in scoring:
            assert list(clf.classes_) == [0, 1]
            p = clf.predict_proba(x_eval)[:, 1]
            batches.append(pd.DataFrame({
                "study": study, "split_seed": seed, "model": model, "condition": condition,
                "record_id": test + 1, "fold": fold, "is_ckd": y.iloc[test].to_numpy(),
                "panel_observed_n": observed.iloc[test].to_numpy(), "prob_ckd": p,
                "predicted_ckd": (p >= 0.5).astype(int)}))
    out = pd.concat(batches, ignore_index=True).sort_values(KEY, ignore_index=True)
    assert not out.duplicated(KEY).any() and out.groupby(["model", "condition"]).size().eq(400).all()
    assert out["prob_ckd"].between(0, 1).all()
    assert out.groupby("record_id")["fold"].nunique().eq(1).all()
    if not is_flag_control:
        pivot = out[out.panel_observed_n.eq(0)].pivot(index=["record_id", "model"],
                                                      columns="condition", values="prob_ckd")
        assert len(pivot) == 90
        np.testing.assert_allclose(pivot["A"], pivot["B"], atol=1e-12, rtol=0)
    return out


def run_experiments():
    X, y = load_input()
    studies = [("standard", seed) for seed in SEEDS] + [("anaemia_restored", 42), ("missing_flags_only", 42)]
    results = []
    with threadpool_limits(limits=1), warnings.catch_warnings():
        warnings.simplefilter("error", ConvergenceWarning)
        for study, seed in studies:
            table = predictions_for_split(X, y, study, seed)
            if study == "standard" and seed == 42:
                ref_path = ROOT / "reference" / "step2_predictions.csv"
                assert sha256(ref_path.read_bytes()).hexdigest() == "94963300f4d86f718070195720f9e931cf16e94c3ecb35b822d886776d4f4778"
                ref = pd.read_csv(ref_path, float_precision="round_trip").sort_values(KEY, ignore_index=True)
                identity = KEY + ["fold", "is_ckd", "panel_observed_n", "predicted_ckd"]
                pd.testing.assert_frame_equal(table[identity], ref[identity])
                np.testing.assert_allclose(table.prob_ckd, ref.prob_ckd, atol=1e-12, rtol=0)
                table["prob_ckd"] = ref["prob_ckd"]
            results.append(table)
    result = pd.concat(results, ignore_index=True)
    assert result.groupby(["split_seed", "record_id"])["fold"].nunique().eq(1).all()
    assert len(result) == 12400
    return result
