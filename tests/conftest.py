import pytest


@pytest.fixture(autouse=True)
def isolated_provider_environment(monkeypatch):
    """Tests opt into fictitious settings, never the running container's keys."""
    for name in (
        "CHAT_PROVIDER",
        "OPENAI_API_KEY",
        "OPENAI_MODEL",
        "GROQ_API_KEY",
        "GROQ_MODEL",
        "LLM_REASONING_EFFORT",
    ):
        monkeypatch.delenv(name, raising=False)
