import base64
import time
from unittest.mock import patch

import pytest
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient
from jose import jwt

from app.main import app, MESSAGE, STATUS, VERSION

TEST_ISSUER = "http://keycloak:8080/realms/hellorealm"
TEST_AUDIENCE = "helloclient"

# Generate an RSA key pair once for the test session
_private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048,
    backend=default_backend(),
)
_private_key_pem = _private_key.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.TraditionalOpenSSL,
    encryption_algorithm=serialization.NoEncryption(),
)


def _int_to_base64url(n: int) -> str:
    length = (n.bit_length() + 7) // 8
    return base64.urlsafe_b64encode(n.to_bytes(length, "big")).rstrip(b"=").decode()


def _build_jwks() -> dict:
    pub_numbers = _private_key.public_key().public_numbers()
    return {
        "keys": [
            {
                "kty": "RSA",
                "use": "sig",
                "alg": "RS256",
                "kid": "test-key",
                "n": _int_to_base64url(pub_numbers.n),
                "e": _int_to_base64url(pub_numbers.e),
            }
        ]
    }


TEST_JWKS = _build_jwks()

# A second RSA key pair — used to sign tokens with a wrong key
_wrong_private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048,
    backend=default_backend(),
)
_wrong_private_key_pem = _wrong_private_key.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.TraditionalOpenSSL,
    encryption_algorithm=serialization.NoEncryption(),
)


def _make_token(
    sub: str = "hellouser",
    exp_offset: int = 3600,
    audience: str = TEST_AUDIENCE,
    issuer: str = TEST_ISSUER,
    private_key_pem: bytes = None,
) -> str:
    now = int(time.time())
    key = private_key_pem if private_key_pem is not None else _private_key_pem
    return jwt.encode(
        {"sub": sub, "iss": issuer, "aud": audience, "iat": now, "exp": now + exp_offset},
        key,
        algorithm="RS256",
    )


def _bearer(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def client():
    with (
        patch("app.auth.get_jwks", return_value=TEST_JWKS),
        patch("app.auth.ISSUER", TEST_ISSUER),
        patch("app.auth.KEYCLOAK_CLIENT_ID", TEST_AUDIENCE),
    ):
        yield TestClient(app)


# --- /health (public) ---

def test_health_no_token(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": STATUS}


def test_health_with_token(client):
    response = client.get("/health", headers=_bearer(_make_token()))
    assert response.status_code == 200
    assert response.json() == {"status": STATUS}


# --- / (protected) ---

def test_root_valid_token(client):
    response = client.get("/", headers=_bearer(_make_token()))
    assert response.status_code == 200
    assert response.json() == {"message": MESSAGE}


def test_root_no_token(client):
    response = client.get("/")
    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_root_invalid_token(client):
    response = client.get("/", headers=_bearer("not.a.valid.token"))
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_root_expired_token(client):
    response = client.get("/", headers=_bearer(_make_token(exp_offset=-1)))
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_root_wrong_key(client):
    response = client.get("/", headers=_bearer(_make_token(private_key_pem=_wrong_private_key_pem)))
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"


def test_root_wrong_audience(client):
    response = client.get("/", headers=_bearer(_make_token(audience="wrongclient")))
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"


def test_root_wrong_issuer(client):
    response = client.get("/", headers=_bearer(_make_token(issuer="http://evil.example.com/realms/hellorealm")))
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"


# --- /version (protected) ---

def test_version_valid_token(client):
    response = client.get("/version", headers=_bearer(_make_token()))
    assert response.status_code == 200
    assert response.json() == {"version": VERSION}


def test_version_no_token(client):
    response = client.get("/version")
    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_version_invalid_token(client):
    response = client.get("/version", headers=_bearer("not.a.valid.token"))
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_version_expired_token(client):
    response = client.get("/version", headers=_bearer(_make_token(exp_offset=-1)))
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_version_wrong_key(client):
    response = client.get("/version", headers=_bearer(_make_token(private_key_pem=_wrong_private_key_pem)))
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"


def test_version_wrong_audience(client):
    response = client.get("/version", headers=_bearer(_make_token(audience="wrongclient")))
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"


def test_version_wrong_issuer(client):
    response = client.get("/version", headers=_bearer(_make_token(issuer="http://evil.example.com/realms/hellorealm")))
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"
