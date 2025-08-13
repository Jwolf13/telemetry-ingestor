import io
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from telemetry.main import create_app
from telemetry.db import Base, get_db
from telemetry import models

@pytest.fixture(scope="function")
def client():
    # Shared in-memory DB so schema persists
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    from telemetry import models as _models  # register tables
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app = create_app()
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c

def register_and_login(client: TestClient, username="alice", password="secret"):
    r = client.post("/auth/register", json={"username": username, "password": password})
    assert r.status_code == 201 or r.status_code == 409
    r = client.post("/auth/login", json={"username": username, "password": password})
    assert r.status_code == 200
    token = r.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

def test_upload_and_list(client: TestClient):
    headers = register_and_login(client)

    # Small CSV sample (2 rows)
    csv_text = "ts,system,metric,value\n2025-08-01T10:00:00,comms,rssi,-65.5\n2025-08-01T10:05:00,comms,rssi,-64.1\n"
    files = {"file": ("sample.csv", io.BytesIO(csv_text.encode("utf-8")), "text/csv")}

    # Use sync=true so background work happens immediately in tests
    r = client.post("/telemetry/upload?sync=true", headers=headers, files=files)
    assert r.status_code == 200
    assert r.json()["processed"] == "sync"

    r = client.get("/telemetry/?limit=10", headers=headers)
    assert r.status_code == 200
    data = r.json()
    assert len(data) == 2
    assert data[0]["system"] == "comms"
