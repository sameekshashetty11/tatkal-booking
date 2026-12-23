from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    DateTime,
    CheckConstraint
)
from sqlalchemy.sql import func

from app.database.base import Base


class Booking(Base):

    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)

    booking_reference = Column(
        String(30),
        unique=True,
        nullable=False
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    schedule_id = Column(
        Integer,
        ForeignKey("train_schedules.id"),
        nullable=False
    )

    status = Column(
        String(20),
        nullable=False,
        default="CONFIRMED"
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('CONFIRMED', 'CANCELLED')",
            name="check_booking_status"
        ),
    )