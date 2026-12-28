import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

# Load environment variables
load_dotenv()

# Check whether a custom database URL is provided
database_url = os.getenv("DATABASE_URL")

if database_url:

    # Use the provided database URL
    engine_options = {
        "pool_pre_ping": True
    }

    # SQLite-specific configuration
    if database_url.startswith("sqlite"):
        engine_options["connect_args"] = {
            "check_same_thread": False
        }

    engine = create_engine(
        database_url,
        **engine_options
    )

else:

    # Default application database: PostgreSQL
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