"""Local simulator HTTP adapter; no session persistence or authentication yet."""

from collections.abc import Iterator
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException
from openai import OpenAI
from pydantic import BaseModel, Field

from app.agent import Agent, AgentError, ChatResult, ProviderTimeout
from app.model_settings import load_model_settings
from app.openai_adapter import OpenAIModel

router = APIRouter(tags=["chat"])


class ChatRequest(BaseModel):
    model_config = {
        "extra": "forbid",
        "json_schema_extra": {"examples": [{"message": "Is laptop-demo in stock?"}]},
    }
    message: str = Field(
        strict=True,
        min_length=1,
        max_length=4000,
        pattern=r"\S",
    )


class ChatError(BaseModel):
    """Public error body; raw provider diagnostics are never returned."""

    detail: str


class ValidationErrorDetail(BaseModel):
    loc: list[str | int]
    msg: str
    type: str
    input: Any = None
    ctx: dict[str, Any] | None = None


class HTTPValidationError(BaseModel):
    """Document the framework's existing validation response without replacing it."""

    detail: list[ValidationErrorDetail]


def get_agent() -> Iterator[Agent]:
    try:
        settings = load_model_settings()
    except ValueError:
        raise HTTPException(503, "Chat provider is not configured.") from None
    # Explicit credentials and endpoint avoid unrelated ambient SDK settings.
    with OpenAI(
        api_key=settings.api_key,
        base_url=settings.base_url,
        timeout=15.0,
        max_retries=0,
    ) as client:
        yield Agent(OpenAIModel(client, settings.model, settings.reasoning_effort))


@router.post(
    "/chat",
    responses={
        200: {
            "model": ChatResult,
            "description": "A reply and the read-only tools actually executed.",
            "content": {
                "application/json": {
                    "examples": {
                        "with_tool_result": {
                            "summary": "The model used the availability tool",
                            "value": {
                                "reply": "laptop-demo has 5 units available.",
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
                            },
                        },
                        "without_tools": {
                            "summary": "The model answered without tools",
                            "value": {"reply": "Hello! How can I help?", "tools": []},
                        },
                    }
                }
            },
        },
        422: {
            "model": HTTPValidationError,
            "description": "The request body failed validation.",
            "content": {
                "application/json": {
                    "examples": {
                        "blank_message": {
                            "summary": "Blank message",
                            "value": {
                                "detail": [
                                    {
                                        "type": "string_pattern_mismatch",
                                        "loc": ["body", "message"],
                                        "msg": "String should match pattern '\\S'",
                                        "input": "   ",
                                        "ctx": {"pattern": "\\S"},
                                    }
                                ]
                            },
                        }
                    },
                }
            },
        },
        502: {
            "model": ChatError,
            "description": (
                "The provider failed, the model returned an invalid response or tool "
                "call, or the agent exhausted its execution limit."
            ),
            "content": {
                "application/json": {
                    "examples": {
                        "provider_failure": {
                            "summary": "The upstream model request failed",
                            "value": {"detail": "Chat provider failed."},
                        },
                        "invalid_model_response": {
                            "summary": "Invalid output, tool call or tool budget",
                            "value": {"detail": "Invalid model response."},
                        },
                        "execution_limit": {
                            "summary": "No final reply within four model requests",
                            "value": {"detail": "Agent execution limit reached."},
                        },
                    }
                }
            },
        },
        503: {
            "model": ChatError,
            "description": (
                "The selected provider's credentials, model or reasoning "
                "configuration is missing or invalid."
            ),
            "content": {
                "application/json": {
                    "examples": {
                        "missing_configuration": {
                            "summary": "The chat provider is not configured",
                            "value": {"detail": "Chat provider is not configured."},
                        }
                    }
                }
            },
        },
        504: {
            "model": ChatError,
            "description": (
                "The upstream model request timed out. The SDK timeout is 15 seconds; "
                "it is not an end-to-end HTTP deadline. Automatic retries are disabled."
            ),
            "content": {
                "application/json": {
                    "examples": {
                        "provider_timeout": {
                            "summary": "The model provider timed out",
                            "value": {"detail": "Chat provider timed out."},
                        }
                    }
                }
            },
        },
    },
)
def chat(
    request: ChatRequest, agent: Annotated[Agent, Depends(get_agent)]
) -> ChatResult:
    """Return a stateless reply and actual read-only tool results.

    HTTP 422 reports request-body validation errors. Send only `message`: a
    nonblank string of at most 4,000 characters. Its `detail` is a list of
    validation errors, unlike the string `detail` in 502/503/504 responses.

    Error responses replace the success body; they do not return `reply` or
    `tools`. Missing provider configuration can fail before body validation.
    """
    try:
        return agent.respond(request.message)
    except ProviderTimeout as error:
        raise HTTPException(504, str(error)) from None
    except AgentError as error:
        raise HTTPException(502, str(error)) from None
