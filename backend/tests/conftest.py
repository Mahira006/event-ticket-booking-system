import os
TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL", "sqlite:///./test_event_booking.db")
if not TEST_DATABASE_URL.startswith("sqlite"):
    from sqlalchemy.engine import make_url
    if not (make_url(TEST_DATABASE_URL).database or "").endswith("_test"):
        raise RuntimeError("Tests drop tables; use a dedicated database ending in _test")
os.environ["DATABASE_URL"] = TEST_DATABASE_URL
os.environ["SECRET_KEY"] = "test-secret-key-that-is-long-enough-for-tests"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.main import app

if TEST_DATABASE_URL.startswith("sqlite"):
    TEST_ENGINE = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
else:
    TEST_ENGINE = create_engine(TEST_DATABASE_URL, pool_pre_ping=True)
TestingSessionLocal = sessionmaker(bind=TEST_ENGINE, autoflush=False, autocommit=False)


@pytest.fixture()
def db_session():
    Base.metadata.create_all(bind=TEST_ENGINE)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=TEST_ENGINE)


@pytest.fixture()
def client(db_session):
    def override_get_db():
        yield db_session
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def customer_token(client):
    response = client.post("/api/auth/register", json={
        "name": "Test Customer",
        "email": "customer@example.com",
        "password": "StrongPass123!"
    })
    assert response.status_code == 201
    login = client.post("/api/auth/login", json={
        "email": "customer@example.com",
        "password": "StrongPass123!"
    })
    return login.json()["access_token"]


@pytest.fixture()
def admin_token(db_session):
    from app.models import User
    from app.security import hash_password, create_access_token
    admin = User(name="Admin", email="admin@test.com", hashed_password=hash_password("AdminPass123!"), role="admin")
    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)
    return create_access_token(str(admin.id))
