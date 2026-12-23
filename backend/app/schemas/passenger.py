from pydantic import BaseModel, Field, ConfigDict
from typing import Literal


# Schema for passenger details
class PassengerCreate(BaseModel):

    passenger_name: str = Field(
        min_length=2,
        max_length=100
    )

    age: int = Field(gt=0, le=120)

    gender: Literal["MALE", "FEMALE", "OTHER"]

    seat_id: int = Field(gt=0)


# Schema for displaying passenger details
class PassengerResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int

    booking_id: int

    seat_id: int

    passenger_name: str

    age: int

    gender: str