from fastapi import APIRouter, Depends, HTTPException,Query
from sqlalchemy.exc import IntegrityError


from app.database.session import get_db
from app.models.train import Train
from app.models.schedule import TrainSchedule
from app.models.seat import Seat
from app.schemas.schedule import ScheduleCreate, ScheduleResponse
from datetime import date
from app.core.date_utils import india_today,india_now

from sqlalchemy import func, or_
from sqlalchemy.orm import Session, aliased

from app.models.station import Station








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
        # Prevent creation of schedules for past dates
    if schedule_data.journey_date < india_today():
        raise HTTPException(
            status_code=400,
            detail="Journey date cannot be in the past"
        )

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

# Search trains by source, destination and journey date
@router.get("/search")
def search_trains(
    source: str = Query(..., min_length=1),
    destination: str = Query(..., min_length=1),
    journey_date: date = Query(...),
    quota: str = Query("TATKAL"),
    db: Session = Depends(get_db)
):

    # Clean user inputs
    source = source.strip().lower()
    destination = destination.strip().lower()
    quota = quota.strip().upper()
        # Prevent searching for past journey dates
    if journey_date < india_today():
        raise HTTPException(
            status_code=400,
            detail="Cannot search for trains on a past date"
        )

    # Validate source and destination
    if source == destination:
        raise HTTPException(
            status_code=400,
            detail="Source and destination cannot be the same"
        )

    # Validate quota
    if quota not in ["TATKAL", "GENERAL"]:
        raise HTTPException(
            status_code=400,
            detail="Quota must be TATKAL or GENERAL"
        )
    # Get current Indian date and time
    current_datetime = india_now()
    current_time = current_datetime.time().replace(tzinfo=None)

    # Create aliases for source and destination stations
    SourceStation = aliased(Station)
    DestinationStation = aliased(Station)

    # Match station code, station name or city
    source_filter = or_(
        func.lower(SourceStation.station_code) == source,
        func.lower(SourceStation.station_name) == source,
        func.lower(SourceStation.city) == source
    )

    destination_filter = or_(
        func.lower(DestinationStation.station_code) == destination,
        func.lower(DestinationStation.station_name) == destination,
        func.lower(DestinationStation.city) == destination
    )

    # Find matching train schedules
    results = (
        db.query(
            TrainSchedule,
            Train,
            SourceStation,
            DestinationStation
        )
        .join(Train, TrainSchedule.train_id == Train.id)
        .join(
            SourceStation,
            Train.source_station_id == SourceStation.id
        )
        .join(
            DestinationStation,
            Train.destination_station_id == DestinationStation.id
        )
        .filter(
            source_filter,
            destination_filter,
            TrainSchedule.journey_date == journey_date
        )
        .order_by(Train.departure_time)
        .all()
    )

    # Prepare search results
    train_results = []

    for schedule, train, source_station, destination_station in results:
        if schedule.journey_date == current_datetime.date():
             if train.departure_time <= current_time:
                 continue
        # Get available seats grouped by quota
        availability_rows = (
            db.query(
                Seat.quota_type,
                func.count(Seat.id)
            )
            .filter(
                Seat.schedule_id == schedule.id,
                Seat.status == "AVAILABLE"
            )
            .group_by(Seat.quota_type)
            .all()
        )

        availability = {
            quota_name: count
            for quota_name, count in availability_rows
        }

        tatkal_available = availability.get("TATKAL", 0)
        general_available = availability.get("GENERAL", 0)

        selected_quota_available = availability.get(quota, 0)

        train_results.append({

            "schedule_id": schedule.id,
            "train_id": train.id,

            "train_number": train.train_number,
            "train_name": train.train_name,

            "source_station": source_station.station_name,
            "source_station_code": source_station.station_code,

            "destination_station": destination_station.station_name,
            "destination_station_code": destination_station.station_code,

            "departure_time": train.departure_time.strftime("%H:%M:%S"),
            "arrival_time": train.arrival_time.strftime("%H:%M:%S"),

            "journey_date": schedule.journey_date.isoformat(),

            "total_seats": train.total_seats,

            "tatkal_available": tatkal_available,
            "general_available": general_available,

            "selected_quota": quota,
            "available_for_selected_quota": selected_quota_available
        })

    return {
        "source": source,
        "destination": destination,
        "journey_date": journey_date.isoformat(),
        "quota": quota,
        "total_trains": len(train_results),
        "trains": train_results
    }
