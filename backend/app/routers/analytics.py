from datetime import datetime, timedelta, timezone
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.alert import Alert
from app.models.ml_result import MLResult
from app.models.reading import Reading
from app.models.sensor import Sensor
from app.schemas.sensor import SensorType

router = APIRouter(prefix="/analytics", tags=["analytics"])

SENSOR_TYPES = ["WEATHER", "AIR_QUALITY", "TRAFFIC", "ENERGY"]
LOCATIONS = ["KL_CITY_CENTRE", "PUTRAJAYA", "PETALING_JAYA", "SHAH_ALAM", "CYBERJAYA"]


@router.get("/ml-results")
async def latest_ml_result(
    result_type: Annotated[str, Query(min_length=1)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, Any] | None:
    result = await db.scalar(
        select(MLResult)
        .where(MLResult.result_type == result_type)
        .order_by(MLResult.created_at.desc())
        .limit(1)
    )
    if result is None:
        return None
    return {
        "id": result.id,
        "result_type": result.result_type,
        "result_json": result.result_json,
        "created_at": result.created_at,
    }


@router.get("/summary")
async def summary(db: Annotated[AsyncSession, Depends(get_db)]) -> dict[str, Any]:
    total_sensors = await db.scalar(select(func.count()).select_from(Sensor))
    active_sensors = await db.scalar(
        select(func.count()).select_from(Sensor).where(Sensor.is_active.is_(True))
    )
    total_readings = await db.scalar(select(func.count()).select_from(Reading))
    total_anomalies = await db.scalar(
        select(func.count()).select_from(Reading).where(Reading.is_anomaly.is_(True))
    )
    open_alerts = await db.scalar(
        select(func.count()).select_from(Alert).where(Alert.status == "OPEN")
    )
    type_rows = (
        await db.execute(select(Sensor.sensor_type, func.count()).group_by(Sensor.sensor_type))
    ).all()
    location_rows = (
        await db.execute(select(Sensor.location, func.count()).group_by(Sensor.location))
    ).all()
    type_counts = dict(type_rows)
    location_counts = dict(location_rows)
    return {
        "total_sensors": total_sensors or 0,
        "active_sensors": active_sensors or 0,
        "total_readings": total_readings or 0,
        "total_anomalies": total_anomalies or 0,
        "open_alerts": open_alerts or 0,
        "by_type": {key: type_counts.get(key, 0) for key in SENSOR_TYPES},
        "by_location": {key: location_counts.get(key, 0) for key in LOCATIONS},
    }


@router.get("/timeseries")
async def timeseries(
    sensor_type: Annotated[SensorType, Query()],
    db: Annotated[AsyncSession, Depends(get_db)],
    hours: Annotated[int, Query(ge=1, le=168)] = 24,
) -> list[dict[str, Any]]:
    bucket = func.date_trunc("hour", Reading.recorded_at)
    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
    query = (
        select(bucket.label("timestamp"), func.avg(Reading.value).label("average"))
        .join(Sensor, Sensor.id == Reading.sensor_id)
        .where(Sensor.sensor_type == sensor_type, Reading.recorded_at >= cutoff)
        .group_by(bucket)
        .order_by(bucket)
    )
    rows = (await db.execute(query)).all()
    return [{"timestamp": timestamp, "average": round(float(average), 2)} for timestamp, average in rows]
