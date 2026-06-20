import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict

AlertStatus = Literal["OPEN", "ACKNOWLEDGED", "RESOLVED"]


class AlertRead(BaseModel):
    id: uuid.UUID
    sensor_id: uuid.UUID
    alert_type: str
    severity: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    message: str
    status: AlertStatus
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AlertStatusUpdate(BaseModel):
    status: AlertStatus
