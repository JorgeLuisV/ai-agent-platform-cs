"""Validated provider configuration; credentials never choose their own endpoint."""

import os
from dataclasses import dataclass, field


@dataclass(frozen=True)
class ModelSettings:
    base_url: str
    api_key: str = field(repr=False)
    model: str
    reasoning_effort: str | None


def load_model_settings() -> ModelSettings:
    provider = os.environ.get("CHAT_PROVIDER", "openai").strip()
    override = os.environ.get("LLM_REASONING_EFFORT", "").strip()
    if provider == "openai":
        base_url = "https://api.openai.com/v1"
        key = os.environ.get("OPENAI_API_KEY", "").strip()
        model = os.environ.get("OPENAI_MODEL", "").strip()
        effort = "none" if model == "gpt-6-luna" else None
        if override and (model != "gpt-6-luna" or override != "none"):
            raise ValueError("Unsupported reasoning configuration.")
    elif provider == "groq":
        base_url = "https://api.groq.com/openai/v1"
        key = os.environ.get("GROQ_API_KEY", "").strip()
        model = os.environ.get("GROQ_MODEL", "openai/gpt-oss-20b").strip()
        if model not in {"openai/gpt-oss-20b", "openai/gpt-oss-120b"}:
            raise ValueError("Unsupported Groq model.")
        effort = override or "low"
        if effort not in {"low", "medium", "high"}:
            raise ValueError("Unsupported reasoning configuration.")
    else:
        raise ValueError("Unsupported chat provider.")
    if not key or not model:
        raise ValueError("Missing provider configuration.")
    return ModelSettings(base_url, key, model, effort)
