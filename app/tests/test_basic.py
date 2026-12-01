import pytest

from fastapi.testclient import TestClient
from app.main import app

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db


test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    bind=test_engine
)
Base.metadata.create_all(bind=test_engine)
client = TestClient(app)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture
def clean_db():
    # Reset the test database before every test
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

app.dependency_overrides[get_db] = override_get_db


def test_get_applications(clean_db):
    response = client.get("/applications")

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)
    assert data == []

def test_create_application(clean_db):
    payload = {
        "company": "Test Company",
        "role": "Software Engineer",
        "salary": 80000,
        "status": "saved",
        "location": "Remote",
        "notes": "Created through pytest"
    }

    response = client.post("/applications", json=payload)

    assert response.status_code == 200

    data = response.json()

    assert data["company"] == "Test Company"
    assert data["role"] == "Software Engineer"
    assert data["salary"] == 80000

def test_invalid_salary(clean_db):
    payload = {
        "company": "Test Company",
        "role": "Software Engineer",
        "salary": -500,
        "status": "saved"
    }

    response = client.post("/applications", json=payload)

    assert response.status_code == 422

def test_missing_company(clean_db):
    payload = {
        "role": "Software Engineer",
        "salary": 80000,
        "status": "saved"
    }

    response = client.post("/applications", json=payload)

    assert response.status_code == 422