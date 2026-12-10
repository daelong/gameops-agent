from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel

from gameops.core.config import Settings


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"


def create_app() -> FastAPI:
    settings = Settings()
    app = FastAPI(title=settings.app_name)

    @app.get("/healthz")
    def healthz() -> HealthResponse:
        return HealthResponse()

    return app
