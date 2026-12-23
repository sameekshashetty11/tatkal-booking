from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    DateTime,
    CheckConstraint,
    UniqueConstraint
)
from sqlalchemy.sql import func

from app.database.base import Base


class Passenger(Base):

    __tablename__ = "passengers"

    id = Column(Integer, primary_key=True, index=True)

    booking_id = Column(
        Integer,
        ForeignKey("bookings.id"),
        nullable=False
    )

    seat_id = Column(
        Integer,
        ForeignKey("seats.id"),
        nullable=False
    )

    passenger_name = Column(
        String(100),
        nullable=False
    )

    age = Column(
        Integer,
        nullable=False
    )

    gender = Column(
        String(20),
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    __table_args__ = (

        CheckConstraint(
            "age > 0 AND age <= 120",
            name="check_passenger_age"
        ),

        UniqueConstraint(
            "booking_id",
            "seat_id",
            name="uq_booking_seat"
        )
    )