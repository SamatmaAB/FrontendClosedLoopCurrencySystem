from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from uuid import UUID
from datetime import datetime
from app.models.events import EventStatus, AttendanceStatus, RewardStatus

# ---------------------------------------
# Shared Base Properties
# ---------------------------------------
class EventBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=100, examples=["Campus Hackathon"])
    description: Optional[str] = Field(None, max_length=500)
    venue: Optional[str] = Field(None, max_length=100, examples=["Main Auditorium"])
    start_time: datetime
    end_time: datetime

# ---------------------------------------
# Input Schemas (What the frontend sends)
# ---------------------------------------
class EventCreate(EventBase):
    wallet_id: Optional[UUID] = Field(None, description="Optional wallet for event funding")

# ---------------------------------------
# Output Schemas (What the API returns)
# ---------------------------------------
class EventResponse(EventBase):
    id: UUID
    status: EventStatus
    created_by: UUID
    created_at: datetime
    updated_at: datetime

    # This tells Pydantic to seamlessly read the SQLAlchemy database models
    model_config = ConfigDict(from_attributes=True)

class EventParticipationResponse(BaseModel):
    id: UUID
    event_id: UUID
    user_id: UUID
    attendance_status: AttendanceStatus
    reward_status: RewardStatus
    checked_in_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)