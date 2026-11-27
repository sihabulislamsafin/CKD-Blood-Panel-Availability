"""Audit the UCI CKD release. Python 3.8+, standard library only."""
import argparse
import csv
import hashlib
import io
import json
import math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# Header of the official UCI tabular CSV. UCI's codebook uses wc and rc aliases.
SCHEMA = [
    ("age", "Age", "years"), ("bp", "Blood pressure", "mmHg"),
    ("sg", "Urine specific gravity", "ordered categories"),
    ("al", "Urine albumin", "dipstick grade 0–5"),
    ("su", "Urine sugar", "dipstick grade 0–5"),
    ("rbc", "Urine red cell status", "normal / abnormal"),
    ("pc", "Urine pus cell status", "normal / abnormal"),
    ("pcc", "Pus cell clumps", "present / notpresent"),
    ("ba", "Bacteria", "present / notpresent"),
    ("bgr", "Random blood glucose", "mg/dL"), ("bu", "Blood urea", "mg/dL"),
    ("sc", "Serum creatinine", "mg/dL"), ("sod", "Sodium", "mEq/L"),
    ("pot", "Potassium", "mEq/L"), ("hemo", "Haemoglobin", "UCI description: gms"),
    ("pcv", "Packed cell volume", "unit unspecified in UCI description"),
    ("wbcc", "White blood cell count", "cells/cubic mm"),
    ("rbcc", "Blood red cell count", "millions/cubic mm"),
    ("htn", "Hypertension", "yes / no"), ("dm", "Diabetes mellitus", "yes / no"),
    ("cad", "Coronary artery disease", "yes / no"), ("appet", "Appetite", "good / poor"),
    ("pe", "Pedal oedema", "yes / no"), ("ane", "Anaemia", "yes / no"),
    ("class", "Recorded CKD status", "ckd / notckd"),
]
HEADER = [field for field, _, _ in SCHEMA]
PANEL = ("hemo", "pcv", "rbcc", "wbcc")
CONTINUOUS = {"age", "bp", "bgr", "bu", "sc", "sod", "pot", *PANEL}
levels = {
    "sg": {"1.005", "1.01", "1.015", "1.02", "1.025"},
    "al": set("012345"), "su": set("012345"),
    "rbc": {"normal", "abnormal"}, "pc": {"normal", "abnormal"},
    "pcc": {"present", "notpresent"}, "ba": {"present", "notpresent"},
    "appet": {"good", "poor"}, "class": {"ckd", "notckd"},
}
for field in ("htn", "dm", "cad", "pe", "ane"):
    levels[field] = {"yes", "no"}

def canonical_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        source = csv.reader(handle)
        if next(source) != HEADER:
            raise ValueError("Unexpected UCI CSV header or column order")
        rows = []
        for pos, record in enumerate(source, 1):
            if len(record) != len(HEADER):
                raise ValueError(f"Unexpected column count in row {pos}")
            values = []
            for name, raw in zip(HEADER, record):
                v = raw.strip()
                if v.lower() in {"nan", "?", ""}:
                    if name == "class":
                        raise ValueError(f"Missing target in row {pos}")
                    v = "NaN"
                elif name in CONTINUOUS:
                    if not math.isfinite(float(v)):
                        raise ValueError(f"Nonfinite number in row {pos} for {name}")
                elif v not in levels[name]:
                    raise ValueError(f"Unrecognized value in row {pos} for {name}: {v!r}")
                values.append(v)
            rows.append(tuple(values))
    tmp = io.StringIO(newline="")
    out = csv.writer(tmp, lineterminator="\n")
    out.writerow(HEADER)
    out.writerows(rows)
    return rows, tmp.getvalue().encode("utf-8")

def audit(rows, content, output):
    output.mkdir(parents=True, exist_ok=True)
    labels = Counter(r[-1] for r in rows)
    panel_idx = [HEADER.index(i) for i in PANEL]
    missing_panel = Counter((r[-1], sum(r[j] == "NaN" for j in panel_idx)) for r in rows)
    dictionary = []
    missing = 0
    for j, (name, desc, unit) in enumerate(SCHEMA):
        per_class = Counter(row[-1] for row in rows if row[j] == "NaN")
        total = sum(per_class.values())
        missing += total if name != "class" else 0
        alias = {"wbcc": "wc", "rbcc": "rc"}.get(name, name)
        role = "retained in A, B, C"
        if name in PANEL:
            role = "observed A / masked B / omitted C"
        elif name == "ane":
            role = "excluded in primary A, B, C"
        elif name == "class":
            role = "outcome only"
        datatype = "numeric" if name in CONTINUOUS else "categorical"
        dictionary.append([name, alias, desc, unit, datatype, role, total,
                           f"{100 * total / len(rows):.2f}", per_class["ckd"], per_class["notckd"]])
    with (output / "data_dictionary.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["csv_column", "codebook_alias", "description", "unit_or_levels", "analysis_type",
                         "primary_role", "missing_n", "missing_pct", "missing_ckd_n", "missing_notckd_n"])
        writer.writerows(dictionary)
    complete = Counter(r[-1] for r in rows if "NaN" not in r[:-1])
    counts = {label: [missing_panel[(label, k)] for k in range(5)] for label in sorted(labels)}
    summary = {
        "csv_sha256_normalized": hashlib.sha256(content).hexdigest(),
        "records": len(rows), "predictors": len(HEADER) - 1, "label_counts": dict(labels),
        "missing_predictor_cells": missing, "total_predictor_cells": len(rows) * (len(HEADER) - 1),
        "complete_records_by_label": dict(complete),
        "excess_exact_duplicate_full_rows": len(rows) - len(set(rows)),
        "excess_exact_duplicate_predictor_vectors": len(rows) - len({r[:-1] for r in rows}),
        "patient_id_in_source": False,
        "panel_fields": PANEL, "panel_missing_k0_to_k4_by_label": counts,
        "rows_with_at_least_one_observed_panel_value": len(rows) - sum(arr[4] for arr in counts.values()),
        "label_blocks_in_original_order": 1 + sum(a[-1] != b[-1] for a, b in zip(rows, rows[1:])),
    }
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, nargs="?", default=ROOT / "data" / "uci_ckd.csv")
    parser.add_argument("--output", type=Path, default=ROOT / "audit")
    parser.add_argument("--write-canonical", type=Path)
    args = parser.parse_args()
    records, canonical = canonical_csv(args.csv)
    if args.write_canonical:
        args.write_canonical.write_bytes(canonical)
    print(json.dumps(audit(records, canonical, args.output), indent=2))
