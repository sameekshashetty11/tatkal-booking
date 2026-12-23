
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.station import Station
from app.schemas.station import StationCreate, StationResponse


router = APIRouter(prefix="/stations", tags=["Stations"])


@router.post("/", response_model=StationResponse)
def create_station(station: StationCreate, db: Session = Depends(get_db)):

    new_station = Station(
        station_name=station.station_name,
        station_code=station.station_code,
        city=station.city
    )

    db.add(new_station)
    db.commit()
    db.refresh(new_station)

    return new_station


@router.get("/", response_model=list[StationResponse])
def get_stations(db: Session = Depends(get_db)):

    stations = db.query(Station).all()

    return stations
