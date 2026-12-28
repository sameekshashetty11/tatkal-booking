import os
import pytest

# Use a separate SQLite database for automated testing.
# This must be set before importing the application.
os.environ["DATABASE_URL"] = "sqlite:///./test_tatkal_test.db"

from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database.connection import engine
from app.database.base import Base
from app.database.session import get_db


# Create a separate session factory for testing
TestingSessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


@pytest.fixture
def client():

    # Reset only the isolated test database
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    # Override the normal database dependency
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    # Remove dependency override after each test
    app.dependency_overrides.clear()