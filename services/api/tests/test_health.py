import os

import pytest
from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)


def test_missing_database(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    assert client.get("/health/live").json() == {"status": "ok"}
    response = client.get("/health/ready")
    assert response.status_code == 503
    assert response.json() == {"status": "unavailable"}


@pytest.mark.skipif(not os.getenv("DATABASE_URL"), reason="Requires pgvector")
def test_database():
    assert client.get("/health/ready").status_code == 200
