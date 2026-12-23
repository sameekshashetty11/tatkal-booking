from datetime import date
from pydantic import BaseModel, Field, ConfigDict


# Schema for creating a train schedule
class ScheduleCreate(BaseModel):

    train_id: int = Field(gt=0)

    journey_date: date

    tatkal_seat_count: int = Field(ge=0)


# Schema for displaying schedule details
class ScheduleResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int

    train_id: int

    journey_date: date

    tatkal_seat_count: int