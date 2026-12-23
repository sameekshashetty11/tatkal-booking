from sqlalchemy import (
    Column,
    Integer,
    Date,
    ForeignKey,
    UniqueConstraint,
    CheckConstraint,
    DateTime
)
from sqlalchemy.sql import func

from app.database.base import Base


class TrainSchedule(Base):

    __tablename__ = "train_schedules"

    id = Column(Integer, primary_key=True, index=True)

    train_id = Column(
        Integer,
        ForeignKey("trains.id"),
        nullable=False
    )

    journey_date = Column(Date, nullable=False)

    tatkal_seat_count = Column(
        Integer,
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    __table_args__ = (
        UniqueConstraint(
            "train_id",
            "journey_date",
            name="uq_train_journey_date"
        ),
        CheckConstraint(
            "tatkal_seat_count >= 0",
            name="check_tatkal_seats_nonnegative"
        )
    )