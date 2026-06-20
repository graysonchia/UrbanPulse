import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

SensorType = Literal["WEATHER", "AIR_QUALITY", "TRAFFIC", "ENERGY"]
Location = Literal["KL_CITY_CENTRE", "PUTRAJAYA", "PETALING_JAYA", "SHAH_ALAM", "CYBERJAYA"]


class SensorCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    sensor_type: SensorType
    location: Location
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    is_active: bool = True


class SensorRead(SensorCreate):
    id: uuid.UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
