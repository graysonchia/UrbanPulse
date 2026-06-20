import uuid
from datetime import datetime
from typing import Any

from pydantic import AliasChoices, BaseModel, ConfigDict, Field


class ReadingCreate(BaseModel):
    sensor_id: uuid.UUID
    value: float
    unit: str = Field(min_length=1, max_length=50)
    metadata_: dict[str, Any] = Field(
        default_factory=dict,
        validation_alias=AliasChoices("metadata", "metadata_"),
        serialization_alias="metadata",
    )
    quality_score: float = Field(ge=0, le=1)
    is_anomaly: bool = False
    recorded_at: datetime

    model_config = ConfigDict(populate_by_name=True)


class ReadingRead(ReadingCreate):
    id: uuid.UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class LatestReading(ReadingRead):
    sensor_name: str
    sensor_type: str
    location: str
