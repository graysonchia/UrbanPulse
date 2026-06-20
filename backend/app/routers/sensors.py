import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.sensor import Sensor
from app.models.user import User
from app.schemas.sensor import Location, SensorCreate, SensorRead, SensorType

router = APIRouter(prefix="/sensors", tags=["sensors"])


@router.get("", response_model=list[SensorRead])
async def list_sensors(
    db: Annotated[AsyncSession, Depends(get_db)],
    sensor_type: Annotated[SensorType | None, Query()] = None,
    location: Annotated[Location | None, Query()] = None,
) -> list[Sensor]:
    query = select(Sensor).order_by(Sensor.sensor_type, Sensor.name)
    if sensor_type:
        query = query.where(Sensor.sensor_type == sensor_type)
    if location:
        query = query.where(Sensor.location == location)
    return list((await db.scalars(query)).all())


@router.get("/{sensor_id}", response_model=SensorRead)
async def get_sensor(sensor_id: uuid.UUID, db: Annotated[AsyncSession, Depends(get_db)]) -> Sensor:
    sensor = await db.get(Sensor, sensor_id)
    if sensor is None:
        raise HTTPException(status_code=404, detail="Sensor not found")
    return sensor


@router.post("", response_model=SensorRead, status_code=status.HTTP_201_CREATED)
async def create_sensor(
    payload: SensorCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[User, Depends(get_current_user)],
) -> Sensor:
    sensor = Sensor(**payload.model_dump())
    db.add(sensor)
    await db.commit()
    await db.refresh(sensor)
    return sensor
