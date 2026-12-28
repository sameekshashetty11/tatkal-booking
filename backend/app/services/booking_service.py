import secrets

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.core.date_utils import india_today, india_now
from app.models.train import Train
from app.models.booking import Booking
from app.models.passenger import Passenger
from app.models.seat import Seat
from app.models.schedule import TrainSchedule
from app.schemas.booking import BookingCreate


# Custom booking error
class BookingServiceError(Exception):

    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(detail)


# Create Booking
def create_booking(
    db: Session,
    user_id: int,
    booking_data: BookingCreate
):

    # Get requested seat IDs
    seat_ids = [
        passenger.seat_id
        for passenger in booking_data.passengers
    ]

    # Prevent duplicate seats in one request
    if len(seat_ids) != len(set(seat_ids)):
        raise BookingServiceError(
            400,
            "A seat cannot be selected more than once"
        )
    # Check whether schedule exists
    schedule = db.query(TrainSchedule).filter(
        TrainSchedule.id == booking_data.schedule_id
    ).first()

    if not schedule:
        raise BookingServiceError(
            404,
            "Train schedule not found"
        )

    try:

        # Prevent booking tickets for past journey dates
        if schedule.journey_date < india_today():
            raise BookingServiceError(
                400,
                "Cannot book tickets for a past journey date"
            )

        # Check whether the train exists
        train = db.query(Train).filter(
            Train.id == schedule.train_id
        ).first()

        if not train:
            raise BookingServiceError(
                404,
                "Train not found"
            )

        # Get current Indian time
        current_datetime = india_now()

        # Prevent booking after the train has departed
        if schedule.journey_date == current_datetime.date():

            current_time = current_datetime.time().replace(
                tzinfo=None
            )

            if train.departure_time <= current_time:
                raise BookingServiceError(
                    400,
                    "Booking is closed because the train has already departed"
                )

        # Lock the selected seat rows
        # This prevents simultaneous users from booking
        # the same seat successfully.
        seats = (
            db.query(Seat)
            .filter(
                Seat.schedule_id == booking_data.schedule_id,
                Seat.id.in_(seat_ids)
            )
            .order_by(Seat.id)
            .with_for_update()
            .all()
        )

        # Verify all requested seats belong to this schedule
        if len(seats) != len(seat_ids):
            raise BookingServiceError(
                404,
                "One or more seats were not found in this schedule"
            )
        if len(seats) != len(seat_ids):
             raise BookingServiceError(
        404,
        "One or more seats were not found in this schedule"
    )
        for seat in seats:
            if seat.quota_type != booking_data.quota_type:
                raise BookingServiceError(
            400,
            "One or more selected seats do not belong to the selected quota"
        )
        # Check seat availability
        for seat in seats:

            if seat.status != "AVAILABLE":
                raise BookingServiceError(
                    409,
                    f"Seat {seat.seat_number} is no longer available"
                )

        # Generate booking reference
        booking_reference = (
            "TKT" + secrets.token_hex(6).upper()
        )

        # Create booking
        new_booking = Booking(
            booking_reference=booking_reference,
            user_id=user_id,
            schedule_id=booking_data.schedule_id,
            status="CONFIRMED"
        )

        db.add(new_booking)

        # Obtain booking ID without committing
        db.flush()

        new_passengers = []

        # Assign passengers and update seats
        for passenger_data in booking_data.passengers:

            seat = next(
                seat for seat in seats
                if seat.id == passenger_data.seat_id
            )

            seat.status = "BOOKED"

            passenger = Passenger(
                booking_id=new_booking.id,
                seat_id=passenger_data.seat_id,
                passenger_name=passenger_data.passenger_name.strip(),
                age=passenger_data.age,
                gender=passenger_data.gender
            )

            new_passengers.append(passenger)

        db.add_all(new_passengers)

        # Save booking, passengers and seat updates together
        db.commit()

        db.refresh(new_booking)

        # Build response
        return {
            "id": new_booking.id,
            "booking_reference": new_booking.booking_reference,
            "user_id": new_booking.user_id,
            "schedule_id": new_booking.schedule_id,
            "status": new_booking.status,
            "created_at": new_booking.created_at,
            "passengers": [
                {
                    "id": passenger.id,
                    "booking_id": passenger.booking_id,
                    "seat_id": passenger.seat_id,
                    "passenger_name": passenger.passenger_name,
                    "age": passenger.age,
                    "gender": passenger.gender
                }
                for passenger in new_passengers
            ]
        }

    except BookingServiceError:
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()

        raise BookingServiceError(
            409,
            "Booking could not be completed due to a database conflict"
        )

    except Exception:
        db.rollback()
        raise


# Cancel Booking
def cancel_booking(
    db: Session,
    user_id: int,
    booking_reference: str
):

    try:

        # Find and lock the booking
        booking = (
            db.query(Booking)
            .filter(
                Booking.booking_reference == booking_reference,
                Booking.user_id == user_id
            )
            .with_for_update()
            .first()
        )

        if not booking:
            raise BookingServiceError(
                404,
                "Booking not found"
            )

        # Check booking status
        if booking.status != "CONFIRMED":
            raise BookingServiceError(
                409,
                "Booking is already cancelled"
            )

        # Retrieve passengers belonging to booking
        passengers = db.query(Passenger).filter(
            Passenger.booking_id == booking.id
        ).all()

        if not passengers:
            raise BookingServiceError(
                409,
                "No passenger records found for this booking"
            )

        seat_ids = sorted({
            passenger.seat_id
            for passenger in passengers
        })

        # Lock all seats belonging to this booking
        seats = (
            db.query(Seat)
            .filter(
                Seat.id.in_(seat_ids),
                Seat.schedule_id == booking.schedule_id
            )
            .order_by(Seat.id)
            .with_for_update()
            .all()
        )

        if len(seats) != len(seat_ids):
            raise BookingServiceError(
                409,
                "Booking seat records are inconsistent"
            )

        # Ensure seats are currently booked
        for seat in seats:

            if seat.status != "BOOKED":
                raise BookingServiceError(
                    409,
                    f"Seat {seat.seat_number} cannot be released safely"
                )

        # Release seats
        for seat in seats:
            seat.status = "AVAILABLE"

        # Update booking status
        booking.status = "CANCELLED"

        # Save both changes together
        db.commit()

        db.refresh(booking)

        # Return updated booking information
        return {
            "id": booking.id,
            "booking_reference": booking.booking_reference,
            "user_id": booking.user_id,
            "schedule_id": booking.schedule_id,
            "status": booking.status,
            "created_at": booking.created_at,
            "passengers": [
                {
                    "id": passenger.id,
                    "booking_id": passenger.booking_id,
                    "seat_id": passenger.seat_id,
                    "passenger_name": passenger.passenger_name,
                    "age": passenger.age,
                    "gender": passenger.gender
                }
                for passenger in passengers
            ]
        }

    except BookingServiceError:
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()
        raise BookingServiceError(
            409,
            "Cancellation could not be completed"
        )

    except Exception:
        db.rollback()
        raise