from fastapi.testclient import TestClient

from app.chat_http import get_agent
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


def test_openapi_documents_chat_errors_without_changing_success_or_validation():
    with TestClient(create_app()) as client:
        response = client.get("/openapi.json")
        docs = client.get("/docs")

    assert response.status_code == docs.status_code == 200
    schema = response.json()
    operation = schema["paths"]["/chat"]["post"]
    responses = operation["responses"]
    assert set(responses) == {"200", "422", "502", "503", "504"}
    assert responses["200"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/ChatResult"
    }
    assert responses["422"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/HTTPValidationError"
    }
    expected = {
        "502": {
            "provider_failure": "Chat provider failed.",
            "invalid_model_response": "Invalid model response.",
            "execution_limit": "Agent execution limit reached.",
        },
        "503": {"missing_configuration": "Chat provider is not configured."},
        "504": {"provider_timeout": "Chat provider timed out."},
    }
    for status, messages in expected.items():
        documented = responses[status]
        assert documented["description"]
        media = documented["content"]["application/json"]
        assert media["schema"] == {"$ref": "#/components/schemas/ChatError"}
        assert {
            name: example["value"] for name, example in media["examples"].items()
        } == {name: {"detail": message} for name, message in messages.items()}
        assert all(example["summary"] for example in media["examples"].values())
    error_schema = schema["components"]["schemas"]["ChatError"]
    assert error_schema["required"] == ["detail"]
    assert error_schema["properties"]["detail"]["type"] == "string"
    assert "422" in operation["description"]


def test_openapi_documents_health_chat_request_and_success_examples():
    with TestClient(create_app()) as client:
        schema = client.get("/openapi.json").json()

    health = schema["paths"]["/health"]["get"]["responses"]["200"]
    assert health["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/HealthStatus"
    }
    health_schema = schema["components"]["schemas"]["HealthStatus"]
    assert health_schema["properties"]["status"]["const"] == "ok"
    assert health_schema["examples"] == [{"status": "ok"}]

    request = schema["components"]["schemas"]["ChatRequest"]
    assert request["examples"] == [{"message": "Is laptop-demo in stock?"}]

    responses = schema["paths"]["/chat"]["post"]["responses"]
    ok = responses["200"]["content"]["application/json"]
    assert ok["schema"] == {"$ref": "#/components/schemas/ChatResult"}
    assert set(ok["examples"]) == {"with_tool_result", "without_tools"}
    assert ok["examples"]["without_tools"]["value"]["tools"] == []
    tool = ok["examples"]["with_tool_result"]["value"]["tools"][0]
    assert tool["name"] == "get_product_availability"
    assert tool["result"]["quantity"] == 5
    invalid = responses["422"]["content"]["application/json"]
    assert invalid["schema"] == {"$ref": "#/components/schemas/HTTPValidationError"}
    assert invalid["examples"]["blank_message"]["value"]["detail"][0]["loc"] == [
        "body",
        "message",
    ]


def test_openapi_local_references_resolve():
    with TestClient(create_app()) as client:
        response = client.get("/openapi.json")
    assert response.status_code == 200
    schema = response.json()
    references = []

    def check(value):
        if isinstance(value, dict):
            reference = value.get("$ref")
            if isinstance(reference, str) and reference.startswith("#/"):
                target = schema
                for token in reference[2:].split("/"):
                    key = token.replace("~1", "/").replace("~0", "~")
                    assert isinstance(target, dict) and key in target, (
                        f"Unresolved OpenAPI reference: {reference}"
                    )
                    target = target[key]
                references.append(reference)
            for nested in value.values():
                check(nested)
        elif isinstance(value, list):
            for nested in value:
                check(nested)

    check(schema)
    assert references


def test_documented_422_example_matches_real_validation_response():
    application = create_app()
    application.dependency_overrides[get_agent] = lambda: None
    with TestClient(application) as client:
        schema = client.get("/openapi.json").json()
        response = client.post("/chat", json={"message": "   "})

    documented = schema["paths"]["/chat"]["post"]["responses"]["422"]
    example = documented["content"]["application/json"]["examples"]["blank_message"]
    assert response.status_code == 422
    assert response.json() == example["value"]
    validation = schema["components"]["schemas"]["HTTPValidationError"]
    assert validation["properties"]["detail"]["type"] == "array"
