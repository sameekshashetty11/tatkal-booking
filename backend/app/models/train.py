
from sqlalchemy import Column, Integer, String, ForeignKey, Time
from app.database.base import Base


class Train(Base):

    __tablename__ = "trains"

    id = Column(Integer, primary_key=True, index=True)

    train_number = Column(String(10), unique=True, nullable=False)

    train_name = Column(String(100), nullable=False)

    source_station_id = Column(Integer, ForeignKey("stations.id"), nullable=False)

    destination_station_id = Column(Integer, ForeignKey("stations.id"), nullable=False)

    departure_time = Column(Time, nullable=False)

    arrival_time = Column(Time, nullable=False)

    total_seats = Column(Integer, nullable=False)
