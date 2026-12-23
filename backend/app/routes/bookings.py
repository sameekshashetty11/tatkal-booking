from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.booking import Booking
from app.models.passenger import Passenger





from app.schemas.booking import BookingCreate, BookingResponse

from app.services.booking_service import (
    create_booking,
    cancel_booking as cancel_booking_service,
    BookingServiceError
)


router = APIRouter(
    prefix="/bookings",
    tags=["Bookings"]
)


# Create Booking API
@router.post("/", response_model=BookingResponse, status_code=201)
def book_tickets(
    booking_data: BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    try:

        booking = create_booking(
            db=db,
            user_id=current_user.id,
            booking_data=booking_data
        )

        return booking

    except BookingServiceError as e:

        raise HTTPException(
            status_code=e.status_code,
            detail=e.detail
        )


def format_booking_response(booking, db):

    passengers = db.query(Passenger).filter(
        Passenger.booking_id == booking.id
    ).all()

    return {
        "id": booking.id,
        "booking_reference": booking.booking_reference,
        "user_id": booking.user_id,
        "schedule_id": booking.schedule_id,
        "status": booking.status,
        "created_at": booking.created_at,

        "passengers": [
            {
                "id": p.id,
                "booking_id": p.booking_id,
                "seat_id": p.seat_id,
                "passenger_name": p.passenger_name,
                "age": p.age,
                "gender": p.gender
            }
            for p in passengers
        ]
    }
# Get all bookings of logged-in user
@router.get(
    "/my-bookings",
    response_model=list[BookingResponse]
)
def get_my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    bookings = db.query(Booking).filter(
        Booking.user_id == current_user.id
    ).order_by(
        Booking.created_at.desc()
    ).all()

    return [
        format_booking_response(booking, db)
        for booking in bookings
    ]
# Get booking by reference
@router.get(
    "/{booking_reference}",
    response_model=BookingResponse
)
def get_booking_by_reference(
    booking_reference: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    booking = db.query(Booking).filter(
        Booking.booking_reference == booking_reference,
        Booking.user_id == current_user.id
    ).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    return format_booking_response(booking, db)
# Cancel Booking API
@router.post(
    "/{booking_reference}/cancel",
    response_model=BookingResponse
)
def cancel_ticket(
    booking_reference: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    try:

        booking = cancel_booking_service(
            db=db,
            user_id=current_user.id,
            booking_reference=booking_reference
        )

        return booking

    except BookingServiceError as e:

        raise HTTPException(
            status_code=e.status_code,
            detail=e.detail
        )