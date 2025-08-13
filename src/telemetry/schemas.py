from datetime import datetime
from pydantic import BaseModel, ConfigDict

# Auth
class UserCreate(BaseModel):
    username: str
    password: str

class UserRead(BaseModel):
    id: int
    username: str
    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

# Telemetry
class TelemetryIn(BaseModel):
    system: str
    metric: str
    value: float
    ts: datetime

class TelemetryRead(TelemetryIn):
    id: int
    owner_id: int
    model_config = ConfigDict(from_attributes=True)
