import os
from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel

from app.chat_http import router


class HealthStatus(BaseModel):
    status: Literal["ok"]

    model_config = {"json_schema_extra": {"examples": [{"status": "ok"}]}}


def create_app() -> FastAPI:
    application = FastAPI(
        title=os.environ.get("APP_NAME", "Multi-Tenant AI Customer Agent"),
        version="0.1.0",
    )

    @application.get("/health", tags=["health"])
    def health() -> HealthStatus:
        """Report process liveness; no external dependencies are checked."""
        return HealthStatus(status="ok")

    application.include_router(router)
    return application


app = create_app()
