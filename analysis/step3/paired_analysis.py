"""Record-paired comparisons and calibration for the frozen CKD study."""
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

RUN = ["study", "split_seed", "model"]
COMPARE = [("A", "B"), ("B", "C")]
METRICS = ["sensitivity", "specificity", "roc_auc", "brier"]
N_BOOT = 2000
BOOT_SEED = 20261125


def cohorts(frame):
    yield "all", frame
    yield "one_or_more_observed", frame.loc[frame.panel_observed_n.gt(0)]
    yield "all_four_absent", frame.loc[frame.panel_observed_n.eq(0)]


def metrics(y, p):
    pred = p >= 0.5
    tp = int(np.sum(y & pred))
    tn = int(np.sum(~y & ~pred))
    fn, fp = int(y.sum()) - tp, int((~y).sum()) - tn
    return {"n": len(y), "n_ckd": tp + fn, "n_non_ckd": tn + fp,
            "tp": tp, "fn": fn, "fp": fp, "tn": tn, "sensitivity": tp/(tp+fn),
            "specificity": tn/(tn+fp), "roc_auc": roc_auc_score(y, p),
            "brier": np.mean((p - y.astype(int))**2)}


def build_tables(predictions):
    rows, pairs, discordant, bins = [], [], [], []
    for keys, group in predictions.groupby(RUN, sort=False):
        meta = dict(zip(RUN, keys))
        primary_split = keys[:2] == ("standard", 42)
        for condition, part in group.groupby("condition", sort=True):
            for cohort, block in cohorts(part):
                y = block.is_ckd.to_numpy(dtype=bool)
                p = block.prob_ckd.to_numpy()
                rows.append({**meta, "cohort": cohort, "condition": condition, **metrics(y, p)})
            if keys[1] == 42:
                p = part.prob_ckd.to_numpy()
                y = part.is_ckd.to_numpy()
                bin_id = np.searchsorted([.2, .4, .6, .8], p, side="right")
                for j in range(5):
                    sel = bin_id == j
                    bins.append({**meta, "condition": condition, "bin": j+1, "lower": j/5,
                                 "upper": (j+1)/5, "n": int(sel.sum()), "ckd_n": int(y[sel].sum()),
                                 "mean_probability": p[sel].mean() if sel.any() else np.nan,
                                 "observed_fraction": y[sel].mean() if sel.any() else np.nan})
        if group["condition"].nunique() == 1:
            continue
        meta_cols = ["record_id", "fold", "is_ckd", "panel_observed_n"]
        wide = group.pivot(index=meta_cols, columns="condition", values="prob_ckd").reset_index()
        assert len(wide) == 400
        for before, after in COMPARE:
            comparison = after + "_minus_" + before
            for cohort, block in cohorts(wide):
                old, new = block[before].ge(.5), block[after].ge(.5)
                y = block.is_ckd.astype(bool)
                recovered = y & ~old & new
                new_miss = y & old & ~new
                avoided_fp = ~y & old & ~new
                new_fp = ~y & ~old & new
                n_pos, n_neg = int(y.sum()), int((~y).sum())
                pairs.append({
                    **meta, "cohort": cohort, "comparison": comparison, "n_ckd": n_pos,
                    "n_non_ckd": n_neg, "ckd_recovered": int(recovered.sum()),
                    "ckd_new_miss": int(new_miss.sum()), "non_ckd_fp_avoided": int(avoided_fp.sum()),
                    "non_ckd_new_fp": int(new_fp.sum()),
                    "sensitivity_change_pp": 100*(recovered.sum()-new_miss.sum())/n_pos,
                    "specificity_change_pp": 100*(avoided_fp.sum()-new_fp.sum())/n_neg,
                    "decisions_changed": int(old.ne(new).sum())})
                if cohort == "all" and primary_split:
                    changes = {"ckd_recovered": recovered, "ckd_new_miss": new_miss,
                               "non_ckd_fp_avoided": avoided_fp, "non_ckd_new_fp": new_fp}
                    for direction, selection in changes.items():
                        for row in block.loc[selection, meta_cols+[before, after]].itertuples(index=False, name=None):
                            record_id, fold, label, n, p0, p1 = row
                            discordant.append({**meta, "comparison": comparison, "direction": direction,
                                               "record_id": record_id, "fold": fold, "is_ckd": label,
                                               "panel_observed_n": n, "probability_before": p0,
                                               "probability_after": p1, "decision_before": int(p0 >= .5),
                                               "decision_after": int(p1 >= .5)})
    return {"condition_metrics": pd.DataFrame(rows), "paired_counts": pd.DataFrame(pairs),
            "changed_records_seed42": pd.DataFrame(discordant),
            "calibration_bins_seed42": pd.DataFrame(bins)}


def auc_for_draws(pos, neg):
    """Probability that a sampled positive outranks a negative, with half credit for ties."""
    neg = np.sort(neg, axis=1)
    auc = np.empty(len(pos))
    for j, (case, control) in enumerate(zip(pos, neg)):
        left = np.searchsorted(control, case, side="left")
        right = np.searchsorted(control, case, side="right")
        auc[j] = (left + right).mean() / (2 * len(control))
    return auc


def compute_intervals(predictions):
    """Reuse identical sampled record indices for every condition and model."""
    part = predictions.query("study == 'standard' and split_seed == 42")
    labels = part.drop_duplicates("record_id").sort_values("record_id").is_ckd.to_numpy(dtype=bool)
    rng = np.random.default_rng(BOOT_SEED)
    draw_pos = rng.choice(np.flatnonzero(labels), size=(N_BOOT, labels.sum()), replace=True)
    draw_neg = rng.choice(np.flatnonzero(~labels), size=(N_BOOT, (~labels).sum()), replace=True)
    result = []
    for model, records in part.groupby("model"):
        wide = records.pivot(index="record_id", columns="condition", values="prob_ckd").sort_index()
        points, draws = {}, {}
        for c in ["A", "B", "C"]:
            p = wide[c].to_numpy()
            points[c] = metrics(labels, p)
            pos, neg = p[draw_pos], p[draw_neg]
            draws[c] = {"sensitivity": (pos >= .5).mean(axis=1), "specificity": (neg < .5).mean(axis=1),
                        "roc_auc": auc_for_draws(pos, neg),
                        "brier": (((1-pos)**2).sum(axis=1) + (neg**2).sum(axis=1)) / len(labels)}
            for i in [0, 37, N_BOOT-1]:
                yy = np.r_[np.ones(pos.shape[1]), np.zeros(neg.shape[1])]
                np.testing.assert_allclose(draws[c]["roc_auc"][i], roc_auc_score(yy, np.r_[pos[i], neg[i]]))
        for entry in ["A", "B", "C", "B_minus_A", "C_minus_B"]:
            for m in METRICS:
                if "_minus_" in entry:
                    after, before = entry.split("_minus_")
                    estimate = points[after][m] - points[before][m]
                    sample = draws[after][m] - draws[before][m]
                else:
                    estimate, sample = points[entry][m], draws[entry][m]
                factor = 100 if m in ["sensitivity", "specificity"] else 1
                unit = ("pp" if "_minus_" in entry else "percent") if factor == 100 else "score"
                lo, hi = np.percentile(sample*factor, [2.5, 97.5])
                result.append({"model": model, "term": entry, "metric": m, "unit": unit,
                               "estimate": estimate*factor, "lo_95": lo, "hi_95": hi})
    return pd.DataFrame(result)
