import json

import httpx2
import pytest
from fastapi.testclient import TestClient
from openai import OpenAI

from app.agent import Agent
from app.chat_http import get_agent
from app.main import create_app
from app.openai_adapter import OpenAIModel


def completion(message, finish_reason="stop"):
    return {
        "id": "completion-demo",
        "object": "chat.completion",
        "created": 0,
        "model": "test-model",
        "choices": [{"index": 0, "finish_reason": finish_reason, "message": message}],
    }


@pytest.mark.parametrize(
    "model", ["test-model", "gpt-6-luna", "gpt-4o-mini", "gpt-6-luna-preview"]
)
def test_http_chat_uses_real_sdk_with_mock_transport(model):
    requests = []

    def handler(request):
        payload = json.loads(request.content)
        requests.append(payload)
        assert request.url.path == "/v1/chat/completions"
        assert payload["model"] == model
        if model == "gpt-6-luna":
            assert payload["reasoning_effort"] == "none"
        else:
            assert "reasoning_effort" not in payload
        assert payload["max_completion_tokens"] == 512
        assert payload["tools"][0]["function"]["name"] == "get_product_availability"
        assert payload["tools"][0]["function"]["strict"] is True
        if len(requests) == 1:
            assert payload["messages"][1] == {
                "role": "user",
                "content": "Stock for laptop-demo?",
            }
            message = {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": "call-demo",
                        "type": "function",
                        "function": {
                            "name": "get_product_availability",
                            "arguments": '{"product_id":"laptop-demo"}',
                        },
                    }
                ],
            }
            return httpx2.Response(200, json=completion(message, "tool_calls"))
        assert len(requests) == 2
        tool_message = payload["messages"][-1]
        assert tool_message["tool_call_id"] == "call-demo"
        assert json.loads(tool_message["content"]) == {
            "product_id": "laptop-demo",
            "status": "found",
            "available": True,
            "quantity": 5,
        }
        return httpx2.Response(
            200, json=completion({"role": "assistant", "content": "There are 5 units."})
        )

    with OpenAI(
        api_key="fictitious-test-key",
        max_retries=0,
        timeout=15,
        http_client=httpx2.Client(transport=httpx2.MockTransport(handler)),
    ) as sdk:
        application = create_app()
        application.dependency_overrides[get_agent] = lambda: Agent(
            OpenAIModel(sdk, model)
        )
        with TestClient(application) as client:
            response = client.post("/chat", json={"message": "Stock for laptop-demo?"})
    assert response.status_code == 200
    assert response.json()["reply"] == "There are 5 units."
    assert response.json()["tools"][0]["result"]["quantity"] == 5
    assert len(requests) == 2


@pytest.mark.parametrize("failure", ["timeout", "unauthorized", "empty", "truncated"])
def test_provider_failures_are_sanitized_and_not_retried(failure):
    attempts = []

    def handler(request):
        attempts.append(request)
        if failure == "timeout":
            raise httpx2.ReadTimeout("sensitive-provider-detail", request=request)
        if failure == "unauthorized":
            return httpx2.Response(401, json={"error": {"message": "sensitive-detail"}})
        if failure == "empty":
            body = completion({"role": "assistant", "content": "unused"})
            body["choices"] = []
        else:
            body = completion({"role": "assistant", "content": "partial"}, "length")
        return httpx2.Response(200, json=body)

    with OpenAI(
        api_key="fictitious-test-key",
        max_retries=0,
        timeout=15,
        http_client=httpx2.Client(transport=httpx2.MockTransport(handler)),
    ) as sdk:
        application = create_app()
        application.dependency_overrides[get_agent] = lambda: Agent(
            OpenAIModel(sdk, "test-model")
        )
        with TestClient(application) as client:
            response = client.post("/chat", json={"message": "Hello"})
    assert response.status_code == (504 if failure == "timeout" else 502)
    assert "sensitive" not in response.text
    assert len(attempts) == 1


@pytest.mark.parametrize(
    "message",
    [
        {"role": "assistant", "content": 42},
        {"role": "assistant", "content": ["oops"]},
        {
            "role": "assistant",
            "content": None,
            "tool_calls": [
                {
                    "id": "call-malformed",
                    "type": "function",
                    "function": {
                        "name": "get_product_availability",
                        "arguments": None,
                    },
                }
            ],
        },
    ],
)
def test_malformed_sdk_field_types_return_safe_http_error(message):
    attempts = []

    def handler(request):
        attempts.append(request)
        return httpx2.Response(200, json=completion(message))

    with OpenAI(
        api_key="fictitious-test-key",
        max_retries=0,
        http_client=httpx2.Client(transport=httpx2.MockTransport(handler)),
    ) as sdk:
        application = create_app()
        application.dependency_overrides[get_agent] = lambda: Agent(
            OpenAIModel(sdk, "test-model")
        )
        with TestClient(application, raise_server_exceptions=False) as client:
            response = client.post(
                "/chat", json={"message": "Check product availability."}
            )

    assert response.status_code == 502
    assert response.json() == {"detail": "Invalid model response."}
    assert len(attempts) == 1
