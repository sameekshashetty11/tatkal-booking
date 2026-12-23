from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database.session import get_db
from app.models.station import Station
from app.schemas.station import StationCreate, StationResponse


router = APIRouter(prefix="/stations", tags=["Stations"])


# Create Station API
@router.post("/", response_model=StationResponse, status_code=201)
def create_station(
    station: StationCreate,
    db: Session = Depends(get_db)
):

    station_code = station.station_code.strip().upper()

    # Check duplicate station code
    existing_station = db.query(Station).filter(
        Station.station_code == station_code
    ).first()

    if existing_station:
        raise HTTPException(
            status_code=409,
            detail="Station code already exists"
        )

    new_station = Station(
        station_name=station.station_name.strip(),
        station_code=station_code,
        city=station.city.strip(),
        state=station.state.strip()
    )

    try:
        db.add(new_station)
        db.commit()
        db.refresh(new_station)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Station could not be created because of a database conflict"
        )

    return new_station


# Get All Stations API
@router.get("/", response_model=list[StationResponse])
def get_stations(db: Session = Depends(get_db)):

    stations = db.query(Station).all()

    return stations