import pytest
from httpx import ASGITransport, AsyncClient
from pydantic import ValidationError
from sqlalchemy.engine import Connection, Engine
from sqlalchemy.exc import OperationalError

from gameops.api.main import create_app


@pytest.mark.anyio
async def test_healthz(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GAMEOPS_APP_NAME", raising=False)

    transport = ASGITransport(app=create_app())
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.anyio
async def test_app_name_from_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GAMEOPS_APP_NAME", "Local GameOps")

    transport = ASGITransport(app=create_app())
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.get("/openapi.json")

    assert response.status_code == 200
    assert response.json()["info"]["title"] == "Local GameOps"


def test_blank_app_name_is_invalid(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GAMEOPS_APP_NAME", " ")

    with pytest.raises(ValidationError, match="app_name"):
        create_app()


@pytest.mark.anyio
async def test_readyz_without_database(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "")

    transport = ASGITransport(app=create_app())
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.get("/readyz")

    assert response.status_code == 503
    assert response.json() == {"status": "not_ready"}


@pytest.mark.anyio
async def test_database_connection_failure_only_affects_readiness(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail_connection(_: Engine) -> Connection:
        raise OperationalError(None, None, OSError("private database detail"))

    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg:///gameops_test")
    monkeypatch.setattr(Engine, "connect", fail_connection)

    app = create_app()
    transport = ASGITransport(app=app)
    async with (
        app.router.lifespan_context(app),
        AsyncClient(transport=transport, base_url="http://testserver") as client,
    ):
        readiness = await client.get("/readyz")
        health = await client.get("/healthz")

    assert readiness.status_code == 503
    assert readiness.json() == {"status": "not_ready"}
    assert health.status_code == 200
    assert health.json() == {"status": "ok"}
