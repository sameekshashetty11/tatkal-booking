from pydantic import BaseModel, ConfigDict


# Individual seat details
class SeatResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    schedule_id: int
    seat_number: str
    quota_type: str
    status: str


# Seat availability summary
class SeatAvailabilityResponse(BaseModel):

    schedule_id: int
    train_id: int
    journey_date: str

    total_seats: int

    tatkal_total: int
    tatkal_available: int

    general_total: int
    general_available: int

    total_available: int
    total_booked: int