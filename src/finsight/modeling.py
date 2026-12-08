"""Train-only preprocessing, bounded estimators and honest score semantics."""
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.neural_network import MLPClassifier
from imblearn.pipeline import Pipeline
from imblearn.over_sampling import SMOTE

SEED = 42
ALGORITHMS = ["logistic_regression", "svm", "random_forest", "mlp"]
METHODS = ["original", "smote", "weighted"]


class Winsorizer(TransformerMixin, BaseEstimator):
    def __init__(self, lower=.005, upper=.995):
        self.lower = lower
        self.upper = upper

    def fit(self, X, y=None):
        self.lower_ = np.quantile(X, self.lower, axis=0)
        self.upper_ = np.quantile(X, self.upper, axis=0)
        return self

    def transform(self, X):
        return np.clip(np.asarray(X, dtype=float), self.lower_, self.upper_)


def make_pipeline(algorithm, method, minority_count):
    weight = "balanced" if method == "weighted" else None
    estimators = {
        "logistic_regression": LogisticRegression(C=1., max_iter=1000, class_weight=weight, random_state=SEED),
        "svm": SVC(C=1., kernel="rbf", gamma="scale", class_weight=weight, probability=False, random_state=SEED, cache_size=256),
        "random_forest": RandomForestClassifier(n_estimators=100, max_depth=8, min_samples_leaf=5,
                                                class_weight=weight, n_jobs=2, random_state=SEED),
        "mlp": MLPClassifier(hidden_layer_sizes=(32, 16), activation="relu", alpha=.01,
                              learning_rate_init=.001, max_iter=200, early_stopping=True,
                              validation_fraction=.15, n_iter_no_change=15, random_state=SEED),
    }
    steps = [("imputer", SimpleImputer(strategy="median")), ("winsor", Winsorizer()), ("scale", StandardScaler())]
    if method == "smote":
        if minority_count < 2:
            raise ValueError("SMOTE requires at least two minority training records.")
        steps.append(("smote", SMOTE(random_state=SEED, k_neighbors=min(5, minority_count - 1), sampling_strategy=.5)))
    steps.append(("classifier", estimators[algorithm]))
    return Pipeline(steps)


def raw_scores(pipeline, X):
    if hasattr(pipeline, "decision_function"):
        return np.asarray(pipeline.decision_function(X), dtype=float)
    p = np.clip(pipeline.predict_proba(X)[:, 1], 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def calibrated_scores(bundle, X):
    raw = raw_scores(bundle["pipeline"], X)
    return bundle["calibrator"].predict_proba(raw.reshape(-1, 1))[:, 1]
