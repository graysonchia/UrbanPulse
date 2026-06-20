from pathlib import Path

import joblib
import numpy as np
import psycopg2
from psycopg2.extras import execute_values, register_uuid

from app.celery_app import celery_app
from app.config import settings

MODEL_PATH = Path(__file__).resolve().parents[3] / "models" / "anomaly_detector.pkl"


def sync_database_url() -> str:
    return settings.DATABASE_URL.replace("postgresql+asyncpg://", "postgresql://", 1)


@celery_app.task(name="app.tasks.anomaly.detect_anomalies")
def detect_anomalies() -> int:
    register_uuid()
    model = joblib.load(MODEL_PATH)

    with psycopg2.connect(sync_database_url()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, value, quality_score
                FROM readings
                ORDER BY recorded_at DESC
                LIMIT 500
                """
            )
            rows = cursor.fetchall()
            if not rows:
                print("Anomaly detection: 0 anomalies found")
                return 0

            features = np.asarray([[row[1], row[2]] for row in rows], dtype=float)
            predictions = model.predict(features)
            updates = [(prediction == -1, reading_id) for (reading_id, _, _), prediction in zip(rows, predictions)]
            execute_values(
                cursor,
                """
                UPDATE readings AS reading
                SET is_anomaly = update_data.is_anomaly
                FROM (VALUES %s) AS update_data(is_anomaly, id)
                WHERE reading.id = update_data.id::uuid
                """,
                updates,
            )

    count = int(np.sum(predictions == -1))
    print(f"Anomaly detection: {count} anomalies found")
    return count
