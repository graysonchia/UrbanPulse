import random
import uuid
from datetime import datetime, timedelta, timezone

import psycopg2
from faker import Faker
from passlib.context import CryptContext
from psycopg2.extras import Json, execute_values, register_uuid

from app.config import settings

DATABASE_URL = settings.DATABASE_URL.replace("postgresql+asyncpg://", "postgresql://", 1)
fake = Faker()
Faker.seed(42)
random.seed(42)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

LOCATIONS = {
    "KL_CITY_CENTRE": ("KL", 3.1390, 101.6869),
    "PUTRAJAYA": ("Putrajaya", 2.9264, 101.6964),
    "PETALING_JAYA": ("Petaling Jaya", 3.1073, 101.6067),
    "SHAH_ALAM": ("Shah Alam", 3.0733, 101.5185),
    "CYBERJAYA": ("Cyberjaya", 2.9213, 101.6559),
}
SENSOR_LABELS = {
    "WEATHER": "Weather Station",
    "AIR_QUALITY": "Air Quality Monitor",
    "TRAFFIC": "Traffic Sensor",
    "ENERGY": "Energy Meter",
}


def reading_values(sensor_type: str) -> tuple[float, str, dict, float, bool]:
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
            ["LOW", "MODERATE", "HIGH", "SEVERE"], weights=[30, 35, 25, 10], k=1
        )[0]
        metadata = {
            "avg_speed": round(random.uniform(10, 90), 1),
            "congestion_level": congestion,
            "incident": False,
        }
        return value, "vehicles/5min", metadata, round(random.uniform(0.8, 1.0), 3), congestion == "SEVERE"

    value = round(random.uniform(10, 500), 2)
    metadata = {
        "voltage": round(random.uniform(220, 240), 1),
        "current": round(random.uniform(5, 50), 1),
        "power_factor": round(random.uniform(0.8, 1.0), 3),
    }
    return value, "kWh", metadata, round(random.uniform(0.7, 1.0), 3), value > 400


def anomaly_message(sensor_name: str, sensor_type: str, value: float, unit: str) -> str:
    labels = {
        "AIR_QUALITY": "Elevated particulate level",
        "TRAFFIC": "Severe congestion detected",
        "ENERGY": "Unusually high energy consumption",
        "WEATHER": "Unusual weather reading",
    }
    return f"{labels[sensor_type]} at {sensor_name}: {value:g} {unit}"


def main() -> None:
    register_uuid()
    print("Connecting to urbanpulse_db...")
    with psycopg2.connect(DATABASE_URL) as connection:
        with connection.cursor() as cursor:
            cursor.execute("TRUNCATE alerts, readings, ml_results, sensors, users RESTART IDENTITY CASCADE")

            users = [
                (uuid.uuid4(), "admin@urbanpulse.my", "admin", pwd_context.hash("password123")),
                (uuid.uuid4(), "analyst1@urbanpulse.my", "analyst1", pwd_context.hash("password123")),
                (uuid.uuid4(), "analyst2@urbanpulse.my", "analyst2", pwd_context.hash("password123")),
            ]
            execute_values(
                cursor,
                "INSERT INTO users (id, email, username, hashed_password) VALUES %s",
                users,
            )
            print("Created 3 users (password: password123).")

            sensors = []
            for sensor_type, label in SENSOR_LABELS.items():
                for location, (display_name, latitude, longitude) in LOCATIONS.items():
                    sensors.append(
                        (
                            uuid.uuid4(),
                            f"{display_name} {label} 1",
                            sensor_type,
                            location,
                            latitude,
                            longitude,
                            True,
                        )
                    )
            execute_values(
                cursor,
                """
                INSERT INTO sensors
                    (id, name, sensor_type, location, latitude, longitude, is_active)
                VALUES %s
                """,
                sensors,
            )
            print("Created 20 sensors.")

            now = datetime.now(timezone.utc)
            reading_rows = []
            alert_rows = []
            total_readings = 0
            for sensor_id, sensor_name, sensor_type, *_ in sensors:
                for index in range(200):
                    value, unit, metadata, quality_score, is_anomaly = reading_values(sensor_type)
                    even_offset = timedelta(seconds=(7 * 24 * 3600) * index / 199)
                    jitter = timedelta(seconds=random.randint(-600, 600))
                    recorded_at = now - even_offset + jitter
                    reading_rows.append(
                        (
                            uuid.uuid4(),
                            sensor_id,
                            value,
                            unit,
                            Json(metadata),
                            quality_score,
                            is_anomaly,
                            recorded_at,
                        )
                    )
                    if is_anomaly:
                        alert_rows.append(
                            (
                                uuid.uuid4(),
                                sensor_id,
                                sensor_type,
                                random.choice(["HIGH", "CRITICAL"]),
                                anomaly_message(sensor_name, sensor_type, value, unit),
                                random.choices(["OPEN", "ACKNOWLEDGED"], weights=[80, 20], k=1)[0],
                                recorded_at,
                            )
                        )
                    total_readings += 1
                    if total_readings % 500 == 0:
                        print(f"Prepared {total_readings}/4000 readings...")

            execute_values(
                cursor,
                """
                INSERT INTO readings
                    (id, sensor_id, value, unit, metadata, quality_score, is_anomaly, recorded_at)
                VALUES %s
                """,
                reading_rows,
                page_size=500,
            )
            execute_values(
                cursor,
                """
                INSERT INTO alerts
                    (id, sensor_id, alert_type, severity, message, status, created_at)
                VALUES %s
                """,
                alert_rows,
                page_size=500,
            )
            print(f"Inserted 4000 readings and {len(alert_rows)} anomaly alerts.")
    print("UrbanPulse seed complete.")


if __name__ == "__main__":
    main()
