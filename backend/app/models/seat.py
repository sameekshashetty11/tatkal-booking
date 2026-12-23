from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    UniqueConstraint,
    CheckConstraint
)

from app.database.base import Base


class Seat(Base):

    __tablename__ = "seats"

    id = Column(Integer, primary_key=True, index=True)

    schedule_id = Column(
        Integer,
        ForeignKey("train_schedules.id", ondelete="CASCADE"),
        nullable=False
    )

    seat_number = Column(String(10), nullable=False)

    quota_type = Column(
        String(20),
        nullable=False
    )

    status = Column(
        String(20),
        nullable=False,
        default="AVAILABLE"
    )

    __table_args__ = (

        UniqueConstraint(
            "schedule_id",
            "seat_number",
            name="uq_schedule_seat"
        ),

        CheckConstraint(
            "quota_type IN ('GENERAL', 'TATKAL')",
            name="check_seat_quota"
        ),

        CheckConstraint(
            "status IN ('AVAILABLE', 'BOOKED')",
            name="check_seat_status"
        )
    )