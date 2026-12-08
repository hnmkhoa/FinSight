"""Trusted local registry, strict financial feature compatibility, deterministic explanation."""
import importlib.metadata
import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from .contracts import ROOT, SCHEMA_VERSION, FEATURE_VERSION, RATIOS, feature_names
from .datasets import checksum
from .features import feature_row
from .financial import FinancialError, calculate_ratios
from .modeling import calibrated_scores


class RegistryError(ValueError):
    pass


def registry():
    path = ROOT / "models/registry.json"
    if not path.exists():
        return []
    try:
        return json.loads(path.read_text(encoding="utf-8"))["models"]
    except (json.JSONDecodeError, KeyError) as exc:
        raise RegistryError("Registry hỏng. Chạy lại scripts/train_models.py --force từ nguồn tin cậy.") from exc


def load_artifact(entry, root=ROOT):
    if entry.get("financial_schema_version") != SCHEMA_VERSION or entry.get("feature_schema_version") != FEATURE_VERSION:
        raise RegistryError("Phiên bản công thức/đặc trưng không tương thích; huấn luyện lại mô hình.")
    if entry.get("ordered_feature_names") != feature_names(entry["strategy"]):
        raise RegistryError("Thứ tự đặc trưng không tương thích.")
    path = (root / entry["artifact_path"]).resolve()
    if not path.is_relative_to((root / "models").resolve()):
        raise RegistryError("Đường dẫn artifact phải nằm trong models/.")
    if not path.is_file():
        raise RegistryError(f"Thiếu {entry['artifact_path']}. Chạy scripts/train_models.py trên dữ liệu đã chuẩn bị.")
    if checksum(path) != entry["artifact_sha256"]:
        raise RegistryError("Checksum mô hình sai. Không tải artifact bị thay đổi; tái tạo từ nguồn tin cậy.")
    for dependency in ("scikit-learn", "imbalanced-learn", "numpy", "joblib"):
        expected = entry.get("dependency_versions", {}).get(dependency)
        current = importlib.metadata.version(dependency)
        if expected and current != expected:
            raise RegistryError(f"Phiên bản {dependency} không khớp ({current} / {expected}). Cài requirements.lock.txt hoặc huấn luyện lại.")
    # Only project-generated local artifacts, never arbitrary user-uploaded pickle/joblib.
    bundle = joblib.load(path)
    if bundle.get("feature_names") != entry["ordered_feature_names"] or bundle.get("feature_schema_version") != FEATURE_VERSION:
        raise RegistryError("Nội dung pipeline không khớp manifest.")
    return bundle


def predict_company(records, entry, company_id, reference_year, explain=True):
    ratios = calculate_ratios(records[records.fiscal_year <= reference_year])
    features = feature_row(ratios, company_id, reference_year, entry["strategy"])
    bundle = load_artifact(entry)
    score = float(calibrated_scores(bundle, features)[0])
    threshold = entry["classification_threshold"]
    explanation = []
    if explain:
        # Local sensitivity to replacing ONE feature by its training median.
        # This is neither additive SHAP nor causal attribution.
        for name in features:
            perturbed = features.copy()
            perturbed[name] = bundle["reference_values"][name]
            altered = float(calibrated_scores(bundle, perturbed)[0])
            ratio, lag = name.rsplit("_t_minus_", 1)
            explanation.append({"feature": name, "ratio": ratio, "financial_year": reference_year - int(lag),
                                "actual_value": float(features[name].iloc[0]),
                                "training_median": bundle["reference_values"][name], "score_difference": score - altered})
        explanation.sort(key=lambda item: abs(item["score_difference"]), reverse=True)
    latest = ratios[(ratios.company_id == company_id) & ratios.fiscal_year.eq(reference_year) & ratios.period_type.eq("annual")].iloc[0]
    global_importance = []
    classifier = bundle["pipeline"].named_steps["classifier"]
    if hasattr(classifier, "feature_importances_"):
        global_importance = sorted([{"feature": name, "importance": float(value)} for name, value in zip(features, classifier.feature_importances_)], key=lambda x: x["importance"], reverse=True)
    coefficients = []
    if entry["algorithm"] == "logistic_regression":
        transformed = features
        for name in ("imputer", "winsor", "scale"):
            transformed = bundle["pipeline"].named_steps[name].transform(transformed)
        coefficients = [{"feature": name, "logit_contribution": float(value)} for name, value in zip(features, transformed[0] * classifier.coef_[0])]
    return {"company_id": company_id, "company_name": str(latest.company_name), "model_id": entry["model_id"],
            "model_version": entry["model_version"], "algorithm": entry["algorithm"], "strategy": entry["strategy"],
            "input_years": [reference_year - entry["strategy"] + 1, reference_year], "prediction_year": reference_year + 1,
            "actual_years": entry["strategy"], "estimated_years": 0,
            "predicted_class": int(score >= threshold), "score": score, "threshold": threshold,
            "score_type": entry["score_type"], "features": features.iloc[0].to_dict(), "compatibility": "compatible",
            "explanation": explanation, "global_importance": global_importance, "logit_contributions": coefficients,
            "explanation_method": "Thay từng đặc trưng bằng trung vị tập huấn luyện; độ nhạy cục bộ, không cộng dồn, không quan hệ nhân quả.",
            "limitations": entry["limitations"]}


def compare_models(records, entries, company_id, reference_year):
    predictions, unavailable = [], []
    for entry in entries:
        try:
            predictions.append(predict_company(records, entry, company_id, reference_year, explain=False))
        except (FinancialError, RegistryError) as exc:
            unavailable.append({"model_id": entry["model_id"], "reason": str(exc)})
    return predictions, unavailable
