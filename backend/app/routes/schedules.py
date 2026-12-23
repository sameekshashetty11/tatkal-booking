from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database.session import get_db
from app.models.train import Train
from app.models.schedule import TrainSchedule
from app.models.seat import Seat
from app.schemas.schedule import ScheduleCreate, ScheduleResponse

from app.schemas.seat import (
    SeatResponse,
    SeatAvailabilityResponse
)





router = APIRouter(
    prefix="/schedules",
    tags=["Schedules"]
)


# Create Train Schedule API
@router.post("/", response_model=ScheduleResponse, status_code=201)
def create_schedule(
    schedule_data: ScheduleCreate,
    db: Session = Depends(get_db)
):

    # Check whether train exists
    train = db.query(Train).filter(
        Train.id == schedule_data.train_id
    ).first()

    if not train:
        raise HTTPException(
            status_code=404,
            detail="Train not found"
        )

    # Check Tatkal quota
    if schedule_data.tatkal_seat_count > train.total_seats:
        raise HTTPException(
            status_code=400,
            detail="Tatkal seats cannot exceed total seats"
        )

    # Check duplicate schedule
    existing_schedule = db.query(TrainSchedule).filter(
        TrainSchedule.train_id == schedule_data.train_id,
        TrainSchedule.journey_date == schedule_data.journey_date
    ).first()

    if existing_schedule:
        raise HTTPException(
            status_code=409,
            detail="Schedule already exists for this date"
        )

    # Create schedule
    new_schedule = TrainSchedule(
        train_id=schedule_data.train_id,
        journey_date=schedule_data.journey_date,
        tatkal_seat_count=schedule_data.tatkal_seat_count
    )

    try:
        db.add(new_schedule)

        # Save schedule temporarily to obtain its ID
        db.flush()

        # Generate individual seats
        seats = []

        for number in range(1, train.total_seats + 1):

            quota = (
                "TATKAL"
                if number <= schedule_data.tatkal_seat_count
                else "GENERAL"
            )

            seat = Seat(
                schedule_id=new_schedule.id,
                seat_number=f"S{number:03d}",
                quota_type=quota,
                status="AVAILABLE"
            )

            seats.append(seat)

        db.add_all(seats)

        # Save schedule and seats together
        db.commit()

        db.refresh(new_schedule)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Schedule or seat inventory conflicts with existing data"
        )

    return new_schedule

# Get all seats for a schedule
@router.get("/{schedule_id}/seats", response_model=list[SeatResponse])
def get_schedule_seats(
    schedule_id: int,
    db: Session = Depends(get_db)
):

    schedule = db.query(TrainSchedule).filter(
        TrainSchedule.id == schedule_id
    ).first()

    if not schedule:
        raise HTTPException(
            status_code=404,
            detail="Schedule not found"
        )

    seats = db.query(Seat).filter(
        Seat.schedule_id == schedule_id
    ).order_by(Seat.seat_number).all()

    return seats
# Get seat availability summary
@router.get(
    "/{schedule_id}/availability",
    response_model=SeatAvailabilityResponse
)
def get_seat_availability(
    schedule_id: int,
    db: Session = Depends(get_db)
):

    # Check schedule
    schedule = db.query(TrainSchedule).filter(
        TrainSchedule.id == schedule_id
    ).first()

    if not schedule:
        raise HTTPException(
            status_code=404,
            detail="Schedule not found"
        )

    # Fetch individual seats
    seats = db.query(Seat).filter(
        Seat.schedule_id == schedule_id
    ).all()

    # Separate by quota
    tatkal_seats = [
        seat for seat in seats
        if seat.quota_type == "TATKAL"
    ]

    general_seats = [
        seat for seat in seats
        if seat.quota_type == "GENERAL"
    ]

    # Count available seats
    tatkal_available = sum(
        seat.status == "AVAILABLE"
        for seat in tatkal_seats
    )

    general_available = sum(
        seat.status == "AVAILABLE"
        for seat in general_seats
    )

    total_available = tatkal_available + general_available

    return {
        "schedule_id": schedule.id,
        "train_id": schedule.train_id,
        "journey_date": schedule.journey_date.isoformat(),

        "total_seats": len(seats),

        "tatkal_total": len(tatkal_seats),
        "tatkal_available": tatkal_available,

        "general_total": len(general_seats),
        "general_available": general_available,

        "total_available": total_available,
        "total_booked": len(seats) - total_available
    }