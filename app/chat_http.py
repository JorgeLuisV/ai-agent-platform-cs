"""Local simulator HTTP adapter; no session persistence or authentication yet."""

import os
from collections.abc import Iterator
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from openai import OpenAI
from pydantic import BaseModel, Field

from app.agent import Agent, AgentError, ChatResult, ProviderTimeout
from app.openai_adapter import OpenAIModel

router = APIRouter(tags=["chat"])


class ChatRequest(BaseModel):
    model_config = {"extra": "forbid"}
    message: str = Field(
        strict=True,
        min_length=1,
        max_length=4000,
        pattern=r"\S",
    )


def get_agent() -> Iterator[Agent]:
    key = os.environ.get("OPENAI_API_KEY", "").strip()
    model = os.environ.get("OPENAI_MODEL", "").strip()
    if not key or not model:
        raise HTTPException(503, "Chat provider is not configured.")
    # Explicit credentials and endpoint avoid unrelated ambient SDK settings.
    with OpenAI(
        api_key=key,
        base_url="https://api.openai.com/v1",
        timeout=15.0,
        max_retries=0,
    ) as client:
        yield Agent(OpenAIModel(client, model))


@router.post("/chat")
def chat(
    request: ChatRequest, agent: Annotated[Agent, Depends(get_agent)]
) -> ChatResult:
    """Return a stateless reply and actual read-only tool results."""
    try:
        return agent.respond(request.message)
    except ProviderTimeout as error:
        raise HTTPException(504, str(error)) from None
    except AgentError as error:
        raise HTTPException(502, str(error)) from None
