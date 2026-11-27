"""Model factory from the executed Step 2 notebook. The forest seed stays at 42."""
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import MissingIndicator, SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

SEED = 42
NUMERIC = ["age", "bp", "bgr", "bu", "sc", "sod", "pot", "hemo", "pcv", "wbcc", "rbcc"]

def make_pipeline(model_name, fields):
    numeric = [f for f in fields if f in NUMERIC]
    categorical = [f for f in fields if f not in NUMERIC]
    num_steps = [("median", SimpleImputer(strategy="median", keep_empty_features=True))]
    if model_name == "Logistic Regression":
        num_steps.append(("scale", StandardScaler()))
        classifier = LogisticRegression(solver="lbfgs", C=1.0, l1_ratio=0.0,
                                        fit_intercept=True, max_iter=5000)
    elif model_name == "Random Forest":
        classifier = RandomForestClassifier(n_estimators=300, criterion="gini",
                                            max_features="sqrt", min_samples_leaf=2,
                                            max_depth=None, bootstrap=True,
                                            random_state=SEED, n_jobs=1)
    else:
        raise ValueError(f"Unknown model {model_name!r}")

    cat_steps = [("mode", SimpleImputer(strategy="most_frequent", keep_empty_features=True)),
                 ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False))]
    transform = ColumnTransformer([
        ("numbers", Pipeline(num_steps), numeric),
        ("categories", Pipeline(cat_steps), categorical),
        ("missing", MissingIndicator(features="all", sparse=False), fields),
    ])
    return Pipeline([("prepare", transform), ("classifier", classifier)])
