from fastapi.testclient import TestClient

from app.main import app, MESSAGE, STATUS, VERSION

client = TestClient(app)


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": MESSAGE}


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": STATUS}


def test_version():
    response = client.get("/version")
    assert response.status_code == 200
    assert response.json() == {"version": VERSION}
