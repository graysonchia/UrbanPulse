import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

import joblib
import numpy as np
import psycopg2
from psycopg2.extras import Json, register_uuid

from app.celery_app import celery_app
from app.config import settings

MODEL_PATH = Path(__file__).resolve().parents[3] / "models" / "energy_forecaster.pkl"


def sync_database_url() -> str:
    return settings.DATABASE_URL.replace("postgresql+asyncpg://", "postgresql://", 1)


@celery_app.task(name="app.tasks.forecaster.forecast_energy")
def forecast_energy() -> dict:
    register_uuid()
    model = joblib.load(MODEL_PATH)

    with psycopg2.connect(sync_database_url()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    date_trunc('hour', readings.recorded_at) AS hour,
                    AVG(readings.value)::float AS average_value
                FROM readings
                JOIN sensors ON sensors.id = readings.sensor_id
                WHERE sensors.sensor_type = 'ENERGY'
                  AND readings.recorded_at >= now() - interval '7 days'
                GROUP BY date_trunc('hour', readings.recorded_at)
                ORDER BY hour
                """
            )
            rows = cursor.fetchall()
            if not rows:
                raise RuntimeError("No ENERGY readings are available for forecasting")

            values = [float(row[1]) for row in rows]
            avg_last_7d = float(np.mean(values))
            lag_2h = values[-2] if len(values) > 1 else values[-1]
            lag_1h = values[-1]
            start = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
            forecast = []

            for offset in range(1, 25):
                forecast_time = start + timedelta(hours=offset)
                features = [[
                    forecast_time.hour,
                    forecast_time.weekday(),
                    lag_1h,
                    lag_2h,
                ]]
                predicted = max(0.0, float(model.predict(features)[0]))
                forecast.append({"hour": offset - 1, "predicted_kwh": round(predicted, 2)})
                lag_2h, lag_1h = lag_1h, predicted

            computed_at = datetime.now(timezone.utc)
            result = {
                "forecast": forecast,
                "computed_at": computed_at.isoformat(),
                "avg_last_7d": round(avg_last_7d, 2),
            }
            cursor.execute(
                """
                INSERT INTO ml_results (id, result_type, result_json)
                VALUES (%s, 'energy_forecast', %s)
                """,
                (uuid.uuid4(), Json(result)),
            )

    print("Energy forecast computed and saved.")
    return result
