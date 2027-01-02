import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

load_dotenv()

database_url = os.getenv("DATABASE_URL")

if database_url:

    # Use Psycopg 3 for PostgreSQL URLs
    if database_url.startswith("postgres://"):
        database_url = database_url.replace(
            "postgres://",
            "postgresql+psycopg://",
            1
        )

    elif database_url.startswith("postgresql://"):
        database_url = database_url.replace(
            "postgresql://",
            "postgresql+psycopg://",
            1
        )

    engine_options = {
        "pool_pre_ping": True
    }

    # SQLite-specific configuration for automated tests
    if database_url.startswith("sqlite"):
        engine_options["connect_args"] = {
            "check_same_thread": False
        }

    engine = create_engine(
        database_url,
        **engine_options
    )

else:

    # Default PostgreSQL configuration
    postgres_url = URL.create(
        drivername="postgresql+psycopg",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "tatkal_db")
    )

    engine = create_engine(
        postgres_url,
        pool_pre_ping=True
    )