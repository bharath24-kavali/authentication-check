from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

MODEL_DIR = Path(__file__).resolve().parent / "artifacts"
MODEL_DIR.mkdir(parents=True, exist_ok=True)
MODEL_PATH = MODEL_DIR / "risk_model.joblib"

FEATURE_COLUMNS = [
    "failed_attempts",
    "login_frequency",
    "device_changes",
    "location_changes",
    "browser_changes",
    "time_between_attempts",
]


class MLRiskModel:
    def __init__(self) -> None:
        self.rf = RandomForestClassifier(n_estimators=100, random_state=42)
        self.logistic = LogisticRegression(max_iter=500)
        self.isolation = IsolationForest(contamination=0.15, random_state=42)
        self.scaler = StandardScaler()
        self.is_trained = False

    def train(self, data: pd.DataFrame) -> None:
        X = data[FEATURE_COLUMNS]
        y = data["label"]
        X_train, _, y_train, _ = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
        scaled = self.scaler.fit_transform(X_train)
        self.rf.fit(X_train, y_train)
        self.logistic.fit(scaled, y_train)
        self.isolation.fit(X_train)
        self.is_trained = True
        joblib.dump(self, MODEL_PATH)

    @classmethod
    def load(cls) -> "MLRiskModel":
        if MODEL_PATH.exists():
            return joblib.load(MODEL_PATH)
        model = cls()
        model.train(generate_synthetic_data())
        return model

    def predict_risk_score(self, features: dict[str, float]) -> tuple[int, dict[str, float]]:
        row = pd.DataFrame([features], columns=FEATURE_COLUMNS)
        rf_proba = float(self.rf.predict_proba(row)[0][1]) if hasattr(self.rf, "predict_proba") else 0.5
        scaled = self.scaler.transform(row)
        logistic_proba = float(self.logistic.predict_proba(scaled)[0][1])
        anomaly = float(-self.isolation.score_samples(row)[0])
        normalized_anomaly = min(max(anomaly / 0.8, 0.0), 1.0)
        score = int(round((rf_proba * 0.45 + logistic_proba * 0.35 + normalized_anomaly * 0.20) * 100))
        score = max(0, min(100, score))
        details = {
            "random_forest": round(rf_proba, 3),
            "logistic_regression": round(logistic_proba, 3),
            "isolation_forest": round(normalized_anomaly, 3),
        }
        return score, details


_cached_model: MLRiskModel | None = None


def get_model() -> MLRiskModel:
    global _cached_model
    if _cached_model is None:
        _cached_model = MLRiskModel.load()
    return _cached_model


def generate_synthetic_data(size: int = 1200) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    failed_attempts = rng.integers(0, 12, size)
    login_frequency = rng.uniform(0, 12, size)
    device_changes = rng.integers(0, 5, size)
    location_changes = rng.integers(0, 5, size)
    browser_changes = rng.integers(0, 4, size)
    time_between_attempts = rng.uniform(1, 60, size)
    label = (
        (failed_attempts >= 4).astype(int)
        + (login_frequency >= 6).astype(int)
        + (device_changes >= 2).astype(int)
        + (location_changes >= 2).astype(int)
        + (browser_changes >= 1).astype(int)
        + (time_between_attempts <= 8).astype(int)
    )
    label = (label >= 3).astype(int)
    return pd.DataFrame(
        {
            "failed_attempts": failed_attempts,
            "login_frequency": login_frequency,
            "device_changes": device_changes,
            "location_changes": location_changes,
            "browser_changes": browser_changes,
            "time_between_attempts": time_between_attempts,
            "label": label,
        }
    )
