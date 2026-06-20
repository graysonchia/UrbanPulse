import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import psycopg2
from sklearn.ensemble import (
    GradientBoostingRegressor,
    IsolationForest,
    RandomForestClassifier,
)
from xgboost import XGBClassifier

from app.config import settings

MODELS_DIR = Path(__file__).resolve().parents[3] / "models"


def sync_database_url() -> str:
    return settings.DATABASE_URL.replace("postgresql+asyncpg://", "postgresql://", 1)


def save_model(model: Any, filename: str) -> None:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODELS_DIR / filename)


def train_anomaly_detector() -> None:
    with psycopg2.connect(sync_database_url()) as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT value, quality_score FROM readings")
            rows = cursor.fetchall()

    if not rows:
        raise RuntimeError("No readings are available to train the anomaly detector")

    features = np.asarray(rows, dtype=float)
    model = IsolationForest(contamination=0.15, random_state=42)
    model.fit(features)
    save_model(model, "anomaly_detector.pkl")
    print("Anomaly detector trained and saved.")


def train_energy_forecaster() -> None:
    with psycopg2.connect(sync_database_url()) as connection:
        query = """
            SELECT readings.recorded_at, readings.value
            FROM readings
            JOIN sensors ON sensors.id = readings.sensor_id
            WHERE sensors.sensor_type = 'ENERGY'
            ORDER BY readings.recorded_at
        """
        frame = pd.read_sql_query(query, connection)

    if frame.empty:
        raise RuntimeError("No ENERGY readings are available to train the forecaster")

    frame["recorded_at"] = pd.to_datetime(frame["recorded_at"], utc=True)
    hourly = (
        frame.set_index("recorded_at")["value"]
        .resample("1h")
        .mean()
        .interpolate(limit_direction="both")
        .to_frame()
    )
    hourly["hour_of_day"] = hourly.index.hour
    hourly["day_of_week"] = hourly.index.dayofweek
    hourly["lag_1h"] = hourly["value"].shift(1)
    hourly["lag_2h"] = hourly["value"].shift(2)
    hourly = hourly.dropna()

    if len(hourly) < 10:
        raise RuntimeError("Not enough hourly ENERGY readings to train the forecaster")

    features = hourly[["hour_of_day", "day_of_week", "lag_1h", "lag_2h"]]
    target = hourly["value"]
    model = GradientBoostingRegressor(n_estimators=100, random_state=42)
    model.fit(features, target)
    save_model(model, "energy_forecaster.pkl")
    print("Energy forecaster trained and saved.")


def parse_metadata(value: Any) -> dict[str, Any]:
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        return json.loads(value)
    return {}


def train_traffic_classifier() -> None:
    with psycopg2.connect(sync_database_url()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT readings.value, readings.recorded_at, readings.metadata
                FROM readings
                JOIN sensors ON sensors.id = readings.sensor_id
                WHERE sensors.sensor_type = 'TRAFFIC'
                """
            )
            rows = cursor.fetchall()

    features = []
    labels = []
    for value, recorded_at, metadata in rows:
        congestion_level = parse_metadata(metadata).get("congestion_level")
        if congestion_level:
            features.append([float(value), recorded_at.hour, recorded_at.weekday()])
            labels.append(congestion_level)

    if not features:
        raise RuntimeError("No labelled TRAFFIC readings are available to train the classifier")

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(features, labels)
    save_model(model, "traffic_classifier.pkl")
    print("Traffic classifier trained and saved.")


def train_maintenance_predictor() -> None:
    with psycopg2.connect(sync_database_url()) as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT value, quality_score, is_anomaly FROM readings")
            rows = cursor.fetchall()

    if not rows:
        raise RuntimeError("No readings are available to train the maintenance predictor")

    features = np.asarray(
        [[float(value), float(quality_score), int(is_anomaly)] for value, quality_score, is_anomaly in rows]
    )
    target = np.asarray([int(float(quality_score) < 0.75) for _, quality_score, _ in rows])
    if len(np.unique(target)) < 2:
        raise RuntimeError("Maintenance training data needs both maintenance and healthy examples")

    model = XGBClassifier(n_estimators=100, random_state=42, eval_metric="logloss")
    model.fit(features, target)
    save_model(model, "maintenance_predictor.pkl")
    print("Maintenance predictor trained and saved.")


if __name__ == "__main__":
    train_anomaly_detector()
    train_energy_forecaster()
    train_traffic_classifier()
    train_maintenance_predictor()
