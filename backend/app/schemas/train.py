from datetime import time
from pydantic import BaseModel, Field, ConfigDict


# Schema for creating a train
class TrainCreate(BaseModel):

    train_number: str = Field(min_length=1, max_length=10)

    train_name: str = Field(min_length=2, max_length=100)

    source_station_id: int = Field(gt=0)

    destination_station_id: int = Field(gt=0)

    departure_time: time

    arrival_time: time

    total_seats: int = Field(gt=0)


# Schema for displaying train details
class TrainResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int

    train_number: str

    train_name: str

    source_station_id: int

    destination_station_id: int

    departure_time: time

    arrival_time: time

    total_seats: int