import os
import tempfile

# Set before importing the app, so tests never touch product.db or your .env values.
_folder = tempfile.TemporaryDirectory()
os.environ.update(
    DATABASE_URL=f"sqlite:///{_folder.name}/test.db",
    SECRET_KEY="test-only-key-that-is-long-enough-123",
    ADMIN_USERNAME="admin",
    ADMIN_PASSWORD="test-password",
)

import pytest
from fastapi.testclient import TestClient

from database import Base, engine
from main import app


@pytest.fixture
def anonymous():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    return TestClient(app)


@pytest.fixture
def client(anonymous):
    response = anonymous.post(
        "/login", json={"username": "admin", "password": "test-password"}
    )
    anonymous.headers["Authorization"] = f"Bearer {response.json()['access_token']}"
    return anonymous


@pytest.fixture
def lamp(client):
    response = client.post(
        "/products",
        json={
            "name": "Desk Lamp",
            "description": "Adjustable LED lamp",
            "price": 34.5,
            "quantity": 5,
            "category": "Home Office",
        },
    )
    assert response.status_code == 201
    return response.json()
