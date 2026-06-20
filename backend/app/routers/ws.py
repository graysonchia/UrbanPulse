import asyncio
from datetime import datetime, timezone

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy import text

from app.core.database import AsyncSessionLocal

router = APIRouter()

LATEST_READINGS_QUERY = text(
    """
    SELECT
        ranked.id,
        ranked.sensor_id,
        ranked.sensor_name,
        ranked.sensor_type,
        ranked.value,
        ranked.unit,
        ranked.metadata,
        ranked.quality_score,
        ranked.is_anomaly,
        ranked.recorded_at
    FROM (
        SELECT
            readings.id,
            readings.sensor_id,
            sensors.name AS sensor_name,
            sensors.sensor_type,
            readings.value,
            readings.unit,
            readings.metadata,
            readings.quality_score,
            readings.is_anomaly,
            readings.recorded_at,
            row_number() OVER (
                PARTITION BY readings.sensor_id
                ORDER BY readings.recorded_at DESC
            ) AS row_number
        FROM readings
        JOIN sensors ON sensors.id = readings.sensor_id
        WHERE sensors.is_active = true
    ) AS ranked
    WHERE ranked.row_number = 1
    ORDER BY ranked.sensor_type, ranked.sensor_name
    """
)


def serialize_reading(row: dict) -> dict:
    return {
        "id": str(row["id"]),
        "sensor_id": str(row["sensor_id"]),
        "sensor_name": row["sensor_name"],
        "sensor_type": row["sensor_type"],
        "value": float(row["value"]),
        "unit": row["unit"],
        "metadata": row["metadata"],
        "quality_score": float(row["quality_score"]),
        "is_anomaly": row["is_anomaly"],
        "recorded_at": row["recorded_at"].isoformat(),
    }


@router.websocket("/ws/sensors")
async def sensor_stream(websocket: WebSocket) -> None:
    await websocket.accept()
    try:
        while True:
            async with AsyncSessionLocal() as session:
                reading_rows = (await session.execute(LATEST_READINGS_QUERY)).mappings().all()
                open_alerts = await session.scalar(
                    text("SELECT count(*) FROM alerts WHERE status = 'OPEN'")
                )
                anomaly_count = await session.scalar(
                    text("SELECT count(*) FROM readings WHERE is_anomaly = true")
                )

            await websocket.send_json(
                {
                    "type": "sensor_update",
                    "readings": [serialize_reading(dict(row)) for row in reading_rows],
                    "open_alerts": int(open_alerts or 0),
                    "anomaly_count": int(anomaly_count or 0),
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                }
            )
            await asyncio.sleep(5)
    except WebSocketDisconnect:
        return
