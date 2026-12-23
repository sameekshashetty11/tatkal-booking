from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database.session import get_db
from app.models.train import Train
from app.models.station import Station
from app.schemas.train import TrainCreate, TrainResponse


router = APIRouter(prefix="/trains", tags=["Trains"])


# Create Train API
@router.post("/", response_model=TrainResponse, status_code=201)
def create_train(
    train: TrainCreate,
    db: Session = Depends(get_db)
):

    train_number = train.train_number.strip()

    # Check duplicate train number
    existing_train = db.query(Train).filter(
        Train.train_number == train_number
    ).first()

    if existing_train:
        raise HTTPException(
            status_code=409,
            detail="Train number already exists"
        )

    # Check source and destination are different
    if train.source_station_id == train.destination_station_id:
        raise HTTPException(
            status_code=400,
            detail="Source and destination stations cannot be the same"
        )

    # Check whether both stations exist
    required_ids = {
        train.source_station_id,
        train.destination_station_id
    }

    existing_ids = {
        row[0] for row in db.query(Station.id).filter(
            Station.id.in_(required_ids)
        ).all()
    }

    if existing_ids != required_ids:
        raise HTTPException(
            status_code=404,
            detail="Source or destination station not found"
        )

    # Create new train
    new_train = Train(
        train_number=train_number,
        train_name=train.train_name.strip(),
        source_station_id=train.source_station_id,
        destination_station_id=train.destination_station_id,
        departure_time=train.departure_time,
        arrival_time=train.arrival_time,
        total_seats=train.total_seats
    )

    try:
        db.add(new_train)
        db.commit()
        db.refresh(new_train)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Train could not be created due to a database conflict"
        )

    return new_train


# Get All Trains API
@router.get("/", response_model=list[TrainResponse])
def get_trains(db: Session = Depends(get_db)):

    trains = db.query(Train).order_by(
        Train.train_number
    ).all()

    return trains


# Get Train by Train Number API
@router.get("/{train_number}", response_model=TrainResponse)
def get_train_by_number(
    train_number: str,
    db: Session = Depends(get_db)
):

    train = db.query(Train).filter(
        Train.train_number == train_number.strip()
    ).first()

    if not train:
        raise HTTPException(
            status_code=404,
            detail="Train not found"
        )

    return train