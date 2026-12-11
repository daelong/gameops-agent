from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI, Response, status
from pydantic import BaseModel

from gameops.core.config import Settings
from gameops.db.session import Database


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"


class ReadinessResponse(BaseModel):
    status: Literal["ready", "not_ready"]


def create_app() -> FastAPI:
    settings = Settings()
    database = (
        Database(settings.database_url) if settings.database_url is not None else None
    )

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        try:
            yield
        finally:
            if database is not None:
                database.engine.dispose()

    app = FastAPI(title=settings.app_name, lifespan=lifespan)

    @app.get("/healthz")
    def healthz() -> HealthResponse:
        return HealthResponse()

    @app.get("/readyz", responses={503: {"model": ReadinessResponse}})
    def readyz(response: Response) -> ReadinessResponse:
        if database is not None and database.is_ready():
            return ReadinessResponse(status="ready")

        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return ReadinessResponse(status="not_ready")

    return app
