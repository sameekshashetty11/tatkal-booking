from sqlalchemy import Column, Integer, String
from app.database.base import Base


class Station(Base):

    __tablename__ = "stations"

    id = Column(Integer, primary_key=True, index=True)

    station_name = Column(String, nullable=False)

    station_code = Column(String, unique=True, nullable=False)

    city = Column(String, nullable=False)

    state = Column(String, nullable=False)