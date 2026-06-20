import uuid
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import joblib
import psycopg2
from psycopg2.extras import Json, register_uuid

from app.celery_app import celery_app
from app.config import settings

MODEL_PATH = Path(__file__).resolve().parents[3] / "models" / "traffic_classifier.pkl"
LEVELS = ["LOW", "MODERATE", "HIGH", "SEVERE"]


def sync_database_url() -> str:
    return settings.DATABASE_URL.replace("postgresql+asyncpg://", "postgresql://", 1)


@celery_app.task(name="app.tasks.traffic.predict_traffic")
def predict_traffic() -> dict:
    register_uuid()
    model = joblib.load(MODEL_PATH)

    with psycopg2.connect(sync_database_url()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT readings.value, readings.recorded_at
                FROM readings
                JOIN sensors ON sensors.id = readings.sensor_id
                WHERE sensors.sensor_type = 'TRAFFIC'
                ORDER BY readings.recorded_at DESC
                LIMIT 200
                """
            )
            rows = cursor.fetchall()
            if not rows:
                raise RuntimeError("No TRAFFIC readings are available for prediction")

            features = [
                [float(value), recorded_at.hour, recorded_at.weekday()]
                for value, recorded_at in rows
            ]
            counts = Counter(str(prediction) for prediction in model.predict(features))
            result = {
                "predictions": {level: counts.get(level, 0) for level in LEVELS},
                "computed_at": datetime.now(timezone.utc).isoformat(),
            }
            cursor.execute(
                """
                INSERT INTO ml_results (id, result_type, result_json)
                VALUES (%s, 'traffic_prediction', %s)
                """,
                (uuid.uuid4(), Json(result)),
            )

    print("Traffic prediction computed.")
    return result
