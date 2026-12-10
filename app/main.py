import os

from fastapi import FastAPI

from app.chat_http import router


def create_app() -> FastAPI:
    application = FastAPI(
        title=os.environ.get("APP_NAME", "Multi-Tenant AI Customer Agent"),
        version="0.1.0",
    )

    @application.get("/health", tags=["health"])
    def health() -> dict[str, str]:
        """Report process liveness; no external dependencies are checked."""
        return {"status": "ok"}

    application.include_router(router)
    return application


app = create_app()
