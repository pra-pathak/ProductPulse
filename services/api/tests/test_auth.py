import time

import jwt
from app.main import app
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from fastapi.testclient import TestClient


def test_bearer_validation(monkeypatch, isolated):
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    issuer = "https://identity.invalid"
    monkeypatch.setenv("AUTH_ISSUER", issuer)
    monkeypatch.setenv("AUTH_AUDIENCE", "pulse")
    monkeypatch.setenv(
        "AUTH_PUBLIC_KEY",
        key.public_key()
        .public_bytes(Encoding.PEM, PublicFormat.SubjectPublicKeyInfo)
        .decode(),
    )
    client = TestClient(app)
    claims = {
        "iss": issuer,
        "sub": "owner",
        "aud": "pulse",
        "exp": int(time.time()) + 60,
    }

    def request(values):
        token = jwt.encode(values, key, algorithm="RS256")
        return client.get("/api/v1/me", headers={"Authorization": "Bearer " + token})

    assert request(claims).status_code == 200
    for changes in [
        {"exp": 1},
        {"iss": "https://other.invalid"},
        {"aud": "other"},
        {"sub": ""},
    ]:
        assert request(claims | changes).status_code == 401
    assert request({"sub": "owner"}).status_code == 401
