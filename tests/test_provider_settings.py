import json
from dataclasses import FrozenInstanceError

import httpx2
import pytest
from fastapi.testclient import TestClient
from openai import OpenAI

from app.main import create_app
from app.model_settings import load_model_settings


@pytest.mark.parametrize(
    ("provider", "model", "override", "effort"),
    [
        ("", "test-model", "", None),
        ("openai", "test-model", "", None),
        ("openai", "gpt-6-luna", "", "none"),
        ("openai", "gpt-6-luna", "none", "none"),
        ("groq", "", "", "low"),
        ("groq", "openai/gpt-oss-20b", "low", "low"),
        ("groq", "openai/gpt-oss-20b", "medium", "medium"),
        ("groq", "openai/gpt-oss-120b", "high", "high"),
    ],
)
def test_chat_selects_provider_credentials_endpoint_and_reasoning(
    monkeypatch, provider, model, override, effort
):
    if provider:
        monkeypatch.setenv("CHAT_PROVIDER", provider)
    provider = provider or "openai"
    monkeypatch.setenv("OPENAI_API_KEY", "fictitious-openai-key")
    monkeypatch.setenv("GROQ_API_KEY", "fictitious-groq-key")
    monkeypatch.setenv("OPENAI_BASE_URL", "https://untrusted.invalid/v1")
    if model:
        monkeypatch.setenv(f"{provider.upper()}_MODEL", model)
    monkeypatch.setenv("LLM_REASONING_EFFORT", override)
    requests = []
    host = "api.groq.com" if provider == "groq" else "api.openai.com"
    path = (
        "/openai/v1/chat/completions" if provider == "groq" else "/v1/chat/completions"
    )

    def handler(request):
        payload = json.loads(request.content)
        requests.append(payload)
        assert request.url.host == host
        assert request.url.path == path
        assert request.headers["authorization"] == f"Bearer fictitious-{provider}-key"
        assert payload["model"] == (model or "openai/gpt-oss-20b")
        assert payload["max_completion_tokens"] == 512
        assert payload["tools"][0]["function"]["strict"] is True
        if effort is None:
            assert "reasoning_effort" not in payload
        else:
            assert payload["reasoning_effort"] == effort
        if len(requests) == 1:
            message = {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": "stock-demo",
                        "type": "function",
                        "function": {
                            "name": "get_product_availability",
                            "arguments": '{"product_id":"laptop-demo"}',
                        },
                    }
                ],
            }
            finish_reason = "tool_calls"
        else:
            tool_message = payload["messages"][-1]
            assert tool_message["tool_call_id"] == "stock-demo"
            assert json.loads(tool_message["content"]) == {
                "product_id": "laptop-demo",
                "status": "found",
                "available": True,
                "quantity": 5,
            }
            message = {"role": "assistant", "content": "5 units available."}
            finish_reason = "stop"
        return httpx2.Response(
            200,
            json={
                "id": "demo",
                "object": "chat.completion",
                "created": 0,
                "model": payload["model"],
                "choices": [
                    {
                        "index": 0,
                        "finish_reason": finish_reason,
                        "message": message,
                    }
                ],
            },
        )

    def sdk(**kwargs):
        assert kwargs["max_retries"] == 0
        assert kwargs["timeout"] == 15.0
        return OpenAI(
            **kwargs, http_client=httpx2.Client(transport=httpx2.MockTransport(handler))
        )

    monkeypatch.setattr("app.chat_http.OpenAI", sdk)
    with TestClient(create_app()) as client:
        response = client.post("/chat", json={"message": "Stock for laptop-demo?"})
    assert response.status_code == 200
    assert response.json() == {
        "reply": "5 units available.",
        "tools": [
            {
                "name": "get_product_availability",
                "result": {
                    "product_id": "laptop-demo",
                    "status": "found",
                    "available": True,
                    "quantity": 5,
                },
            }
        ],
    }
    assert len(requests) == 2


@pytest.mark.parametrize(
    ("provider", "model", "effort", "key"),
    [
        ("unknown", "test-model", "", "fictitious-key"),
        ("groq", "openai/gpt-oss-20b", "none", "fictitious-key"),
        ("groq", "openai/gpt-oss-20b", "invalid", "fictitious-key"),
        ("groq", "unsupported-model", "", "fictitious-key"),
        ("groq", "openai/gpt-oss-20b", "", ""),
        ("groq", "openai/gpt-oss-20b", "", "   "),
        ("openai", "gpt-6-luna", "", ""),
        ("openai", "gpt-6-luna", "low", "fictitious-key"),
        ("openai", "test-model", "low", "fictitious-key"),
        ("openai", "", "", "fictitious-key"),
    ],
)
def test_invalid_provider_configuration_never_creates_a_client(
    monkeypatch, provider, model, effort, key
):
    monkeypatch.setenv("CHAT_PROVIDER", provider)
    monkeypatch.setenv(f"{provider.upper()}_MODEL", model)
    monkeypatch.setenv(f"{provider.upper()}_API_KEY", key)
    monkeypatch.setenv("LLM_REASONING_EFFORT", effort)
    # A credential for another provider must never be used as a fallback.
    if provider == "groq":
        monkeypatch.setenv("OPENAI_API_KEY", "fictitious-other-key")
        monkeypatch.setenv("OPENAI_MODEL", "gpt-6-luna")
    elif provider == "openai":
        monkeypatch.setenv("GROQ_API_KEY", "fictitious-other-key")

    def unexpected_client(**kwargs):
        raise AssertionError("Invalid configuration reached the provider client")

    monkeypatch.setattr("app.chat_http.OpenAI", unexpected_client)
    with TestClient(create_app()) as client:
        response = client.post("/chat", json={"message": "Hello"})
        health = client.get("/health")
    assert response.status_code == 503
    assert response.json() == {"detail": "Chat provider is not configured."}
    assert health.status_code == 200
    assert health.json() == {"status": "ok"}


def test_settings_hide_credentials_and_default_blank_effort(monkeypatch):
    monkeypatch.setenv("CHAT_PROVIDER", "groq")
    monkeypatch.setenv("GROQ_API_KEY", "fictitious-secret-marker")
    monkeypatch.setenv("LLM_REASONING_EFFORT", "   ")
    settings = load_model_settings()
    assert settings.model == "openai/gpt-oss-20b"
    assert settings.reasoning_effort == "low"
    assert "fictitious-secret-marker" not in repr(settings)
    with pytest.raises(FrozenInstanceError):
        settings.api_key = "replacement"
