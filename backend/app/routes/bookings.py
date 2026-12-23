from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.core.dependencies import get_current_user
from app.models.user import User

from app.schemas.booking import BookingCreate, BookingResponse

from app.services.booking_service import (
    create_booking,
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