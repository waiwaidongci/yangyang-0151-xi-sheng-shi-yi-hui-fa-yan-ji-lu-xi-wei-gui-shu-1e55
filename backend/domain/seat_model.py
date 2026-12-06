"""Evaluate attribution by holding out complete sessions, then rank eligible seats."""
from collections import Counter
from hashlib import sha256
import json

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

from domain.metadata_features import DIMENSIONS, encode


def model():
    return LogisticRegression(C=1.5, max_iter=400, solver="lbfgs")


def estimate(history, row, active_seats):
    sessions = sorted({item["recorded_session"] for item in history})
    if len(sessions) < 5:
        raise ValueError("至少需要五场已审定会议的元数据")
    holdout = set(sessions[-2:])
    training = [item for item in history if item["recorded_session"] not in holdout]
    validation = [item for item in history if item["recorded_session"] in holdout]
    labels = [item["awarded_seat"] for item in training]
    if len(Counter(labels)) < 2:
        raise ValueError("训练数据须覆盖多席位")
    candidate = model().fit(encode(training), labels)
    check = accuracy_score(
        [item["awarded_seat"] for item in validation], candidate.predict(encode(validation)),
    )
    fitted = model().fit(encode(history), [item["awarded_seat"] for item in history])
    probabilities = fitted.predict_proba(encode([row]))[0]
    ranking = sorted(
        ({"seat": seat, "probability": round(float(prob), 6)}
         for seat, prob in zip(fitted.classes_.tolist(), probabilities, strict=True) if seat in active_seats),
        key=lambda item: (-item["probability"], item["seat"]),
    )
    if len(ranking) < 2:
        raise ValueError("已建模席位与当场席位的交集不足两席")
    return {
        "ranking": ranking,
        "holdout_accuracy": round(float(check), 4),
        "holdout_sessions": sorted(holdout),
        "sample_count": len(history),
        "feature_dimensions": DIMENSIONS,
        "training_sha256": sha256(json.dumps(history, sort_keys=True).encode()).hexdigest(),
    }
