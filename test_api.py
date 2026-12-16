import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from app.database import Base, session
from app.main import app

data = {"name": " Juan ", "email": "Juan@example.com"}


@pytest.fixture
def client():
    # TestClient dispatches synchronous routes to a worker thread.
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)

    def isolated():
        with Session(engine, expire_on_commit=False) as db:
            yield db

    app.dependency_overrides[session] = isolated
    try:
        with TestClient(app) as client:
            yield client
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_flow(client):
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/docs").is_success
    assert len(client.get("/openapi.json").json()["paths"]) == 4
    result = client.post("/customers", json=data)
    assert result.status_code == 201
    row = result.json()
    assert row["status"] == "PENDING" and row["name"] == "Juan"
    assert client.get("/customers/1").json() == row
    assert client.get("/customers?status=ACTIVE").json() == []
    row["status"] = "ACTIVE"
    assert client.patch("/customers/1/status", json={"status": "ACTIVE"}).json() == row
    assert client.get("/customers?status=ACTIVE").json() == [row]


def test_delete(client):
    customer_id = client.post("/customers", json=data).json()["id"]
    path = f"/customers/{customer_id}"
    result = client.delete(path)
    assert result.status_code == 204 and not result.content
    assert client.get(path).status_code == 404
    assert client.delete(path).status_code == 404


def test_duplicate(client):
    client.post("/customers", json=data)
    assert (
        client.post(
            "/customers", json={**data, "email": "juan@example.com"}
        ).status_code
        == 409
    )


@pytest.mark.parametrize(
    "invalid",
    [
        {"email": "a@b"},
        {"email": "fgfgfdgfd"},
        {"email": "a..b@example.com"},
        {"email": "a" * 65 + "@example.com"},
        {"email": "ana@-example.com"},
        {"name": " "},
        {"name": "<b>Ana</b>"},
        {"name": "Ana\x00Ruiz"},
        {"name": "1234"},
        {"name": "A" * 101},
        {"status": "ACTIVE"},
    ],
)
def test_input(client, invalid):
    assert client.post("/customers", json=data | invalid).status_code == 422


def test_errors(client):
    assert client.get("/customers/1").status_code == 404
    assert client.get("/customers?status=OTHER").status_code == 422
    assert (
        client.patch("/customers/1/status", json={"status": "OTHER"}).status_code == 422
    )
    assert (
        client.patch("/customers/1/status", json={"status": "BLOCKED"}).status_code
        == 404
    )
