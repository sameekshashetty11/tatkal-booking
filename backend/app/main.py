from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException
from sqlalchemy import text

from app.database.connection import engine
from app.database.base import Base
from app.models.user import User
from app.models.station import Station
from app.models.train import Train
from app.models.schedule import TrainSchedule
from app.models.seat import Seat
from app.models.booking import Booking
from app.models.passenger import Passenger




from app.routes.bookings import router as booking_router
from app.routes.trains import router as train_router
from app.routes.users import router as user_router
from app.routes.stations import router as station_router
from app.routes.schedules import router as schedule_router

import os

app = FastAPI(title="Tatkal Booking API")

allowed_origins = [
    "http://127.0.0.1:5500",
    "http://localhost:5500",
    "http://127.0.0.1:5501",
    "http://localhost:5501"
]

frontend_url = os.getenv("FRONTEND_URL")

if frontend_url:
    allowed_origins.append(frontend_url.rstrip("/"))

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
app.include_router(station_router)
app.include_router(train_router)
app.include_router(user_router)
app.include_router(schedule_router)
app.include_router(booking_router)

# Create database tables
Base.metadata.create_all(bind=engine)


# Register user routes



@app.get("/")
def home():
    return {
        "message": "Tatkal booking API is running"
    }


@app.get("/db-check")
def check_database():

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "success",
            "message": "PostgreSQL connected successfully!"
        }

    except Exception as e:
        print("Database error:", e)

        raise HTTPException(
            status_code=500,
            detail="Database connection failed"
        )
