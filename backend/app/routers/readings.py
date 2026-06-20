import uuid
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.reading import Reading
from app.models.sensor import Sensor
from app.models.user import User
from app.schemas.reading import LatestReading, ReadingCreate, ReadingRead
from app.schemas.sensor import SensorType

router = APIRouter(prefix="/readings", tags=["readings"])


def latest_to_dict(row: Any) -> dict[str, Any]:
    reading, name, sensor_type, location = row
    return {
        "id": reading.id,
        "sensor_id": reading.sensor_id,
        "value": reading.value,
        "unit": reading.unit,
        "metadata_": reading.metadata_,
        "quality_score": reading.quality_score,
        "is_anomaly": reading.is_anomaly,
        "recorded_at": reading.recorded_at,
        "created_at": reading.created_at,
        "sensor_name": name,
        "sensor_type": sensor_type,
        "location": location,
    }


@router.get("/latest", response_model=list[LatestReading])
async def latest_readings(db: Annotated[AsyncSession, Depends(get_db)]) -> list[dict[str, Any]]:
    latest = (
        select(Reading.sensor_id, func.max(Reading.recorded_at).label("recorded_at"))
        .group_by(Reading.sensor_id)
        .subquery()
    )
    query = (
        select(Reading, Sensor.name, Sensor.sensor_type, Sensor.location)
        .join(
            latest,
            and_(
                Reading.sensor_id == latest.c.sensor_id,
                Reading.recorded_at == latest.c.recorded_at,
            ),
        )
        .join(Sensor, Sensor.id == Reading.sensor_id)
        .order_by(Sensor.sensor_type, Sensor.name)
    )
    return [latest_to_dict(row) for row in (await db.execute(query)).all()]


@router.get("", response_model=list[ReadingRead])
async def list_readings(
    db: Annotated[AsyncSession, Depends(get_db)],
    sensor_id: Annotated[uuid.UUID | None, Query()] = None,
    sensor_type: Annotated[SensorType | None, Query()] = None,
    limit: Annotated[int, Query(ge=1, le=200)] = 200,
) -> list[Reading]:
    query = select(Reading)
    if sensor_type:
        query = query.join(Sensor).where(Sensor.sensor_type == sensor_type)
    if sensor_id:
        query = query.where(Reading.sensor_id == sensor_id)
    query = query.order_by(Reading.recorded_at.desc()).limit(limit)
    return list((await db.scalars(query)).all())


@router.post("", response_model=ReadingRead, status_code=status.HTTP_201_CREATED)
async def create_reading(
    payload: ReadingCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[User, Depends(get_current_user)],
) -> Reading:
    if await db.get(Sensor, payload.sensor_id) is None:
        raise HTTPException(status_code=404, detail="Sensor not found")
    data = payload.model_dump()
    reading = Reading(**data)
    db.add(reading)
    await db.commit()
    await db.refresh(reading)
    return reading
