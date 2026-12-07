from fastapi.testclient import TestClient

from app.main import create_app


def test_health_reports_liveness():
    with TestClient(create_app()) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.text == '{"status":"ok"}'
    assert response.headers["content-type"] == "application/json"
    assert response.json() == {"status": "ok"}


def test_openapi_documents_health_with_default_name(monkeypatch):
    monkeypatch.delenv("APP_NAME", raising=False)

    with TestClient(create_app()) as client:
        response = client.get("/openapi.json")
        docs = client.get("/docs")

    assert response.status_code == 200
    schema = response.json()
    assert schema["info"]["title"] == "Multi-Tenant AI Customer Agent"
    assert "200" in schema["paths"]["/health"]["get"]["responses"]
    assert docs.status_code == 200


def test_environment_configures_application_name(monkeypatch):
    monkeypatch.setenv("APP_NAME", "Preparation Demo")

    with TestClient(create_app()) as client:
        response = client.get("/openapi.json")
        health = client.get("/health")
        docs = client.get("/docs")

    assert response.status_code == 200
    assert response.json()["info"]["title"] == "Preparation Demo"
    assert health.status_code == 200
    assert health.text == '{"status":"ok"}'
    assert health.headers["content-type"] == "application/json"
    assert health.json() == {"status": "ok"}
    assert "/health" in response.json()["paths"]
    assert docs.status_code == 200
