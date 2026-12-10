import pytest
from httpx import ASGITransport, AsyncClient
from pydantic import ValidationError

from gameops.api.main import create_app


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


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
