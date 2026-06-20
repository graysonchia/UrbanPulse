from celery import Celery

from app.config import settings

celery_app = Celery(
    "urbanpulse",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=[
        "app.tasks.simulator",
        "app.tasks.anomaly",
        "app.tasks.forecaster",
        "app.tasks.traffic",
    ],
)

celery_app.autodiscover_tasks(["app.tasks"])
celery_app.conf.update(
    timezone="Asia/Kuala_Lumpur",
    enable_utc=True,
    beat_schedule={
        "simulate-sensor-readings-every-30s": {
            "task": "app.tasks.simulator.simulate_readings",
            "schedule": 30.0,
        },
        "detect-anomalies-every-60s": {
            "task": "app.tasks.anomaly.detect_anomalies",
            "schedule": 60.0,
        },
        "forecast-energy-every-5min": {
            "task": "app.tasks.forecaster.forecast_energy",
            "schedule": 300.0,
        },
        "predict-traffic-every-60s": {
            "task": "app.tasks.traffic.predict_traffic",
            "schedule": 60.0,
        },
    },
)

celery_app.loader.import_default_modules()
