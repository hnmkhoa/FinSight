import numpy as np
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             roc_auc_score, average_precision_score, confusion_matrix,
                             roc_curve, precision_recall_curve, brier_score_loss)
from sklearn.calibration import calibration_curve


def classification_metrics(y, scores, threshold, probability=False):
    y = np.asarray(y)
    scores = np.asarray(scores)
    predicted = (scores >= threshold).astype(int)
    two_classes = len(np.unique(y)) == 2
    result = {"n": len(y), "positives": int(y.sum()), "accuracy": float(accuracy_score(y, predicted)),
              "precision": float(precision_score(y, predicted, zero_division=0)),
              "recall": float(recall_score(y, predicted, zero_division=0)),
              "f1": float(f1_score(y, predicted, zero_division=0)),
              "roc_auc": float(roc_auc_score(y, scores)) if two_classes else None,
              "average_precision": float(average_precision_score(y, scores)) if two_classes else None,
              "confusion_matrix": confusion_matrix(y, predicted, labels=[0, 1]).tolist()}
    if probability:
        result["brier_score"] = float(brier_score_loss(y, scores))
    return result


def threshold_from_validation(y, p):
    precision, recall, thresholds = precision_recall_curve(y, p)
    f1 = np.divide(2 * precision[:-1] * recall[:-1], precision[:-1] + recall[:-1],
                   out=np.zeros_like(precision[:-1]), where=(precision[:-1] + recall[:-1]) > 0)
    return float(thresholds[int(np.argmax(f1))])


def curves(y, p):
    fpr, tpr, _ = roc_curve(y, p)
    precision, recall, _ = precision_recall_curve(y, p)
    observed, predicted = calibration_curve(y, p, n_bins=8, strategy="quantile")
    return {"roc": {"fpr": fpr.tolist(), "tpr": tpr.tolist()},
            "precision_recall": {"precision": precision.tolist(), "recall": recall.tolist()},
            "calibration": {"observed_fraction": observed.tolist(), "mean_predicted": predicted.tolist()}}
