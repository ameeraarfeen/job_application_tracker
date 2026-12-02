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
    yield

    # Teardown: remove dependency override
    app.dependency_overrides.pop(get_db, None)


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


def test_get_application_by_id(clean_db):
    payload = {
        "company": "Google",
        "role": "ML Engineer",
        "salary": 100000,
        "status": "saved"
    }

    create_response = client.post("/applications", json=payload)

    application_id = create_response.json()["id"]

    response = client.get(f"/applications/{application_id}")

    assert response.status_code == 200
    assert response.json()["company"] == "Google"

def test_get_nonexistent_application(clean_db):
    response = client.get("/applications/9999")

    assert response.status_code == 404

def test_update_application(clean_db):
    payload = {
        "company": "Google",
        "role": "ML Engineer",
        "salary": 100000,
        "status": "saved"
    }

    create_response = client.post("/applications", json=payload)
    application_id = create_response.json()["id"]

    update_payload = {
        "status": "applied"
    }

    response = client.patch(
        f"/applications/{application_id}",
        json=update_payload
    )

    assert response.status_code == 200
    assert response.json()["status"] == "applied"

def test_update_nonexistent_application(clean_db):
    response = client.patch(
        "/applications/9999",
        json={"status": "applied"}
    )

    assert response.status_code == 404

def test_delete_application(clean_db):
    payload = {
        "company": "Microsoft",
        "role": "Python Developer",
        "salary": 90000,
        "status": "saved"
    }

    create_response = client.post("/applications", json=payload)
    application_id = create_response.json()["id"]

    response = client.delete(f"/applications/{application_id}")

    assert response.status_code == 200

    get_response = client.get(f"/applications/{application_id}")

    assert get_response.status_code == 404

def test_delete_nonexistent_application(clean_db):
    response = client.delete("/applications/9999")

    assert response.status_code == 404

def test_update_application_status(clean_db):
    payload = {
        "company": "Amazon",
        "role": "SDE Intern",
        "salary": 80000,
        "status": "saved"
    }

    create_response = client.post("/applications", json=payload)
    application_id = create_response.json()["id"]

    response = client.patch(
        f"/applications/{application_id}/status",
        json={"status": "interview"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "interview"

def test_update_status_nonexistent_application(clean_db):
    response = client.patch(
        "/applications/9999/status",
        json={"status": "interview"}
    )

    assert response.status_code == 404

def test_invalid_application_status(clean_db):
    payload = {
        "company": "Google",
        "role": "ML Engineer",
        "salary": 100000,
        "status": "hired123"
    }

    response = client.post("/applications", json=payload)

    assert response.status_code == 422