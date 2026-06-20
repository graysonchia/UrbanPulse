import random
import uuid

import psycopg2
from psycopg2.extras import Json, register_uuid

from app.celery_app import celery_app
from app.config import settings


def sync_database_url() -> str:
    return settings.DATABASE_URL.replace("postgresql+asyncpg://", "postgresql://", 1)


def generate_reading(sensor_type: str) -> tuple[float, str, dict, float, bool]:
    if sensor_type == "WEATHER":
        value = round(random.uniform(22, 35), 2)
        metadata = {
            "humidity": round(random.uniform(60, 95), 1),
            "rainfall": round(random.uniform(0, 50), 1),
            "wind_speed": round(random.uniform(0, 30), 1),
        }
        return value, "celsius", metadata, round(random.uniform(0.7, 1.0), 3), False

    if sensor_type == "AIR_QUALITY":
        value = round(random.uniform(0, 150), 2)
        metadata = {
            "co2": round(random.uniform(400, 1200), 1),
            "no2": round(random.uniform(10, 200), 1),
            "aqi": random.randint(0, 200),
        }
        return value, "μg/m³", metadata, round(random.uniform(0.6, 1.0), 3), value > 100

    if sensor_type == "TRAFFIC":
        value = float(random.randint(0, 500))
        congestion = random.choices(
            ["LOW", "MODERATE", "HIGH", "SEVERE"],
            weights=[30, 35, 25, 10],
            k=1,
        )[0]
        metadata = {
            "avg_speed": round(random.uniform(10, 90), 1),
            "congestion_level": congestion,
            "incident": random.random() < 0.03,
        }
        return (
            value,
            "vehicles/5min",
            metadata,
            round(random.uniform(0.8, 1.0), 3),
            congestion == "SEVERE",
        )

    value = round(random.uniform(10, 500), 2)
    metadata = {
        "voltage": round(random.uniform(220, 240), 1),
        "current": round(random.uniform(5, 50), 1),
        "power_factor": round(random.uniform(0.8, 1.0), 3),
    }
    return value, "kWh", metadata, round(random.uniform(0.7, 1.0), 3), value > 400


def alert_message(sensor_name: str, sensor_type: str, value: float, unit: str) -> str:
    descriptions = {
        "WEATHER": "Unusual weather reading",
        "AIR_QUALITY": "Elevated particulate level",
        "TRAFFIC": "Severe congestion detected",
        "ENERGY": "Unusually high energy consumption",
    }
    return f"{descriptions[sensor_type]} at {sensor_name}: {value:g} {unit}"


@celery_app.task(name="app.tasks.simulator.simulate_readings")
def simulate_readings() -> int:
    register_uuid()
    count = 0
    with psycopg2.connect(sync_database_url()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, name, sensor_type
                FROM sensors
                WHERE is_active = true
                ORDER BY sensor_type, name
                """
            )
            sensors = cursor.fetchall()

            for sensor_id, sensor_name, sensor_type in sensors:
                value, unit, metadata, quality_score, is_anomaly = generate_reading(sensor_type)
                cursor.execute(
                    """
                    INSERT INTO readings
                        (id, sensor_id, value, unit, metadata, quality_score, is_anomaly, recorded_at)
                    VALUES
                        (%s, %s, %s, %s, %s, %s, %s, now())
                    """,
                    (
                        uuid.uuid4(),
                        sensor_id,
                        value,
                        unit,
                        Json(metadata),
                        quality_score,
                        is_anomaly,
                    ),
                )
                if is_anomaly:
                    cursor.execute(
                        """
                        INSERT INTO alerts
                            (id, sensor_id, alert_type, severity, message, status)
                        VALUES
                            (%s, %s, %s, %s, %s, 'OPEN')
                        """,
                        (
                            uuid.uuid4(),
                            sensor_id,
                            sensor_type,
                            random.choice(["HIGH", "CRITICAL"]),
                            alert_message(sensor_name, sensor_type, value, unit),
                        ),
                    )
                count += 1

    print(f"Simulated {count} new readings")
    return count
