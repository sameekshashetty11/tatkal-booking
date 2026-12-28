from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from typing import Literal
from app.schemas.passenger import (
    PassengerCreate,
    PassengerResponse
)


# Schema for creating a booking
class BookingCreate(BaseModel):

    schedule_id: int = Field(gt=0)

    quota_type: Literal["TATKAL", "GENERAL"]

    passengers: list[PassengerCreate] = Field(
        min_length=1
    )


# Schema for displaying booking details
class BookingResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int

    booking_reference: str

    user_id: int

    schedule_id: int

    status: str

    created_at: datetime

    passengers: list[PassengerResponse]