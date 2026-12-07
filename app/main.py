import os

from fastapi import FastAPI


def create_app() -> FastAPI:
    application = FastAPI(
        title=os.environ.get("APP_NAME", "Multi-Tenant AI Customer Agent"),
        version="0.1.0",
    )

    @application.get("/health", tags=["health"])
    def health() -> dict[str, str]:
        """Report process liveness; no external dependencies are checked."""
        return {"status": "ok"}

    return application


app = create_app()
