import os

import httpx
import pytest

APP_URL = os.getenv("APP_URL", "")
KEYCLOAK_URL = os.getenv("KEYCLOAK_URL", "")
KEYCLOAK_REALM = os.getenv("KEYCLOAK_REALM", "")
KEYCLOAK_CLIENT_ID = os.getenv("KEYCLOAK_CLIENT_ID", "")
TEST_USER = os.getenv("TEST_USER", "")
TEST_USER_PASSWORD = os.getenv("TEST_USER_PASSWORD", "")

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        not all([APP_URL, KEYCLOAK_URL, KEYCLOAK_REALM, KEYCLOAK_CLIENT_ID, TEST_USER, TEST_USER_PASSWORD]),
        reason="Integration env vars not set",
    ),
]


@pytest.fixture(scope="session")
def token():
    url = f"{KEYCLOAK_URL}/realms/{KEYCLOAK_REALM}/protocol/openid-connect/token"
    response = httpx.post(url, data={
        "grant_type": "password",
        "client_id": KEYCLOAK_CLIENT_ID,
        "username": TEST_USER,
        "password": TEST_USER_PASSWORD,
    })
    response.raise_for_status()
    return response.json()["access_token"]


def _bearer(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


# --- /health (public) ---

def test_health_no_token():
    response = httpx.get(f"{APP_URL}/health")
    assert response.status_code == 200


def test_health_with_token(token):
    response = httpx.get(f"{APP_URL}/health", headers=_bearer(token))
    assert response.status_code == 200


# --- / (protected) ---

def test_root_valid_token(token):
    response = httpx.get(f"{APP_URL}/", headers=_bearer(token))
    assert response.status_code == 200


def test_root_no_token():
    response = httpx.get(f"{APP_URL}/")
    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


# --- /version (protected) ---

def test_version_valid_token(token):
    response = httpx.get(f"{APP_URL}/version", headers=_bearer(token))
    assert response.status_code == 200


def test_version_no_token():
    response = httpx.get(f"{APP_URL}/version")
    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"
