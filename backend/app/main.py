
from fastapi import FastAPI, HTTPException
from sqlalchemy import text

from app.database.connection import engine
from app.database.base import Base
from app.models.user import User

app = FastAPI(title="Tatkal Booking API")


# Create database tables
Base.metadata.create_all(bind=engine)


@app.get("/")
def home():
    return {"message": "Tatkal booking API is running"}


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
