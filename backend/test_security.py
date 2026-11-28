from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)

TEST_API_KEY = "test-only-api-key-12345"


def test_health_endpoint_is_public():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_api_rejects_missing_key(monkeypatch):
    monkeypatch.setenv("IAM_API_KEY", TEST_API_KEY)

    response = client.get("/api/scan/latest")

    assert response.status_code == 401
    assert response.json()["detail"] == "API key is required."


def test_api_rejects_invalid_key(monkeypatch):
    monkeypatch.setenv("IAM_API_KEY", TEST_API_KEY)

    response = client.get(
        "/api/scan/latest",
        headers={
            "X-API-Key": "wrong-key"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid API key."


def test_api_rejects_when_key_not_configured(monkeypatch):
    monkeypatch.delenv("IAM_API_KEY", raising=False)

    response = client.get("/api/scan/latest")

    assert response.status_code == 503


def test_api_accepts_valid_key(monkeypatch):
    monkeypatch.setenv("IAM_API_KEY", TEST_API_KEY)

    response = client.get(
        "/api/scan/latest",
        headers={
            "X-API-Key": TEST_API_KEY
        }
    )

    # The request passed authentication.
    # It may return 200 or 404 depending on whether a scan exists
    # and how your latest-scan route handles an empty database.
    assert response.status_code in (200, 404)


def test_invalid_profile_name_is_rejected(monkeypatch):
    monkeypatch.setenv("IAM_API_KEY", TEST_API_KEY)

    response = client.post(
        "/api/scan/start",
        headers={
            "X-API-Key": TEST_API_KEY
        },
        json={
            "profile_name": "invalid profile name!"
        }
    )

    assert response.status_code == 422